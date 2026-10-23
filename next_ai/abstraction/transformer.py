"""Transformer decodificador pequeno: a referência com unidades fixas do plano 04.

Segue o padrão dos modelos abertos atuais (estilo Llama). Não é uma arquitetura
nova; é o grupo de controle. Cada componente registra o que faz, por que é
usado e qual premissa carrega, porque são essas premissas que a arquitetura
própria pretende questionar.

    IDs -> embeddings -> N x [RMSNorm -> atenção causal (RoPE) -> + residual
                              RMSNorm -> SwiGLU               -> + residual]
        -> RMSNorm -> pontuação de cada token possível como próximo
"""

from dataclasses import asdict, dataclass
import math

import torch
from torch import nn
from torch.nn import functional as F


IGNORE_INDEX = -100


@dataclass(frozen=True)
class TransformerConfig:
    """Formato da rede. Não diz nada sobre o que ela sabe."""

    vocab_size: int = 48
    context_length: int = 512
    d_model: int = 128      # largura do vetor de cada token
    n_layers: int = 4
    n_heads: int = 4
    ffn_hidden: int = 352   # ~8/3 de d_model, convenção do SwiGLU
    rope_base: float = 10000.0
    norm_eps: float = 1e-5

    def __post_init__(self):
        if self.d_model % self.n_heads or (self.d_model // self.n_heads) % 2:
            raise ValueError("d_model deve ser divisível por n_heads, com cabeças de dimensão par.")

    @property
    def head_dim(self) -> int:
        return self.d_model // self.n_heads

    def to_dict(self) -> dict:
        return asdict(self)


class RMSNorm(nn.Module):
    """Mantém a escala dos vetores estável antes de cada sub-bloco.

    Sem isso, os valores crescem ou somem ao atravessar as camadas e o treino
    fica instável. É mais barata que LayerNorm porque não subtrai a média.
    """

    def __init__(self, dim: int, eps: float):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x):
        # Uma operação fundida equivale a x / √(média(x²) + eps) · peso.
        return F.rms_norm(x, (x.shape[-1],), self.weight, self.eps)


def rope_tables(config: TransformerConfig):
    half = config.head_dim // 2
    freqs = config.rope_base ** (-torch.arange(half, dtype=torch.float32) / half)
    angles = torch.outer(torch.arange(config.context_length, dtype=torch.float32), freqs)
    angles = torch.cat((angles, angles), dim=-1)  # a mesma rotação nas duas metades
    return angles.cos(), angles.sin()


def apply_rope(x, cos, sin):
    """RoPE: gira pares de coordenadas conforme a posição.

    O produto entre consulta e chave passa a depender da distância entre os
    tokens. A rede conhece a ordem sem uma tabela de posições aprendida.
    Os pares são (i, i + metade), forma equivalente e mais barata que intercalar.
    """
    half = x.shape[-1] // 2
    rotated = torch.cat((-x[..., half:], x[..., :half]), dim=-1)
    return x * cos + rotated * sin


class CausalSelfAttention(nn.Module):
    """Único ponto em que tokens trocam informação: cada um consulta os anteriores.

    Premissa: comparar cada token com todos os anteriores. Custo: cresce com o
    quadrado do comprimento (uma matriz T x T por cabeça e por camada).
    """

    def __init__(self, config: TransformerConfig):
        super().__init__()
        self.n_heads, self.head_dim = config.n_heads, config.head_dim
        self.qkv = nn.Linear(config.d_model, 3 * config.d_model, bias=False)
        self.out = nn.Linear(config.d_model, config.d_model, bias=False)

    def forward(self, x, cos, sin, past=None):
        batch, length, width = x.shape
        q, k, v = (t.view(batch, length, self.n_heads, self.head_dim).transpose(1, 2)
                   for t in self.qkv(x).split(width, dim=-1))
        q, k = apply_rope(q, cos, sin), apply_rope(k, cos, sin)
        if past is None:
            # Equivale a softmax(q·kᵀ/√d com o futuro mascarado)·v, em uma operação otimizada.
            mixed = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        else:
            # KV cache: chaves e valores dos tokens anteriores já foram calculados.
            # Só os tokens novos são processados; cada um vê o passado e os novos anteriores.
            k, v = torch.cat((past[0], k), dim=2), torch.cat((past[1], v), dim=2)
            offset = k.shape[2] - length
            mask = torch.arange(k.shape[2], device=x.device) <= offset + torch.arange(length, device=x.device)[:, None]
            mixed = F.scaled_dot_product_attention(q, k, v, attn_mask=mask)
        return self.out(mixed.transpose(1, 2).reshape(batch, length, width)), (k, v)


class SwiGLU(nn.Module):
    """Transforma cada token isoladamente; concentra a maior parte dos pesos.

    Interpretabilidade sugere que boa parte dos "fatos" mora aqui, espalhada.
    Premissa: todos esses pesos trabalham para todo token, precisando ou não.
    """

    def __init__(self, config: TransformerConfig):
        super().__init__()
        self.gate = nn.Linear(config.d_model, config.ffn_hidden, bias=False)
        self.up = nn.Linear(config.d_model, config.ffn_hidden, bias=False)
        self.down = nn.Linear(config.ffn_hidden, config.d_model, bias=False)

    def forward(self, x):
        return self.down(F.silu(self.gate(x)) * self.up(x))


class Block(nn.Module):
    """Atenção e SwiGLU somadas ao fluxo residual.

    A soma preserva o que já existia e deixa o gradiente atravessar muitas
    camadas. Premissa: profundidade fixa; todo token passa por todos os blocos.
    """

    def __init__(self, config: TransformerConfig):
        super().__init__()
        self.attn_norm = RMSNorm(config.d_model, config.norm_eps)
        self.attn = CausalSelfAttention(config)
        self.ffn_norm = RMSNorm(config.d_model, config.norm_eps)
        self.ffn = SwiGLU(config)

    def forward(self, x, cos, sin, past=None):
        mixed, present = self.attn(self.attn_norm(x), cos, sin, past)
        x = x + mixed
        return x + self.ffn(self.ffn_norm(x)), present


class Transformer(nn.Module):
    """IDs -> pontuações (logits) do próximo token em cada posição."""

    def __init__(self, config: TransformerConfig):
        super().__init__()
        self.config = config
        # Embedding: troca cada ID por um vetor aprendido. O ID é só uma etiqueta;
        # o significado surge da posição do vetor no espaço.
        self.embed = nn.Embedding(config.vocab_size, config.d_model)
        self.blocks = nn.ModuleList(Block(config) for _ in range(config.n_layers))
        self.norm = RMSNorm(config.d_model, config.norm_eps)
        self.lm_head = nn.Linear(config.d_model, config.vocab_size, bias=False)
        self.lm_head.weight = self.embed.weight  # a mesma tabela lê e escreve tokens
        cos, sin = rope_tables(config)
        self.register_buffer("rope_cos", cos, persistent=False)
        self.register_buffer("rope_sin", sin, persistent=False)
        for module in self.modules():
            if isinstance(module, (nn.Linear, nn.Embedding)):
                nn.init.normal_(module.weight, std=0.02)
        # Quem escreve no fluxo residual começa menor, para a soma de muitos
        # blocos não aumentar a escala inicial.
        for name, param in self.named_parameters():
            if name.endswith(("attn.out.weight", "ffn.down.weight")):
                nn.init.normal_(param, std=0.02 / math.sqrt(2 * config.n_layers))

    def forward(self, input_ids, labels=None):
        logits, _ = self.extend(input_ids)
        loss = None
        if labels is not None:
            # Entropia cruzada: o quanto a rede se surpreendeu com o token correto.
            loss = F.cross_entropy(logits.view(-1, logits.size(-1)), labels.view(-1), ignore_index=IGNORE_INDEX)
        return logits, loss

    def extend(self, input_ids, cache=None):
        """Processa tokens novos a partir de um cache; devolve logits e o cache atualizado.

        Custo do cache: guarda chaves e valores de todo token já visto, em todas
        as camadas. Em LLMs grandes, essa memória cresce com o contexto e
        frequentemente supera a dos próprios pesos durante a geração.
        """
        start = 0 if cache is None else cache[0][0].shape[2]
        end = start + input_ids.shape[1]
        if end > self.config.context_length:
            raise ValueError(f"Sequência com {end} tokens excede o contexto de {self.config.context_length}.")
        cos, sin = self.rope_cos[start:end], self.rope_sin[start:end]
        x = self.embed(input_ids)
        present = []
        for index, block in enumerate(self.blocks):
            x, kv = block(x, cos, sin, None if cache is None else cache[index])
            present.append(kv)
        hidden = self.norm(x)
        if not torch.is_grad_enabled():
            self.last_hidden = hidden  # estado interno ao agir, para a ponte sempre ativa (plano 10)
        return self.lm_head(hidden), present


    def hidden_and_logits(self, input_ids):
        """Estado interno final de cada posição (antes da leitura em tokens) e os logits.

        Usado pela ponte neural (plano 10) como o "z" da rede; não muda nada no resto.
        """
        x = self.embed(input_ids)
        cos, sin = self.rope_cos[: input_ids.shape[1]], self.rope_sin[: input_ids.shape[1]]
        for block in self.blocks:
            x, _ = block(x, cos, sin, None)
        hidden = self.norm(x)
        return hidden, self.lm_head(hidden)


def parameter_breakdown(model: Transformer) -> dict[str, int]:
    """Pesos por componente; o peso compartilhado entra uma única vez."""
    groups = {"embeddings": 0, "atencao": 0, "swiglu": 0, "normalizacao": 0}
    for name, param in model.named_parameters():
        key = ("embeddings" if name.startswith("embed.") else "atencao" if ".attn." in name
               else "swiglu" if ".ffn." in name else "normalizacao")
        groups[key] += param.numel()
    groups["total"] = sum(groups.values())
    return groups
