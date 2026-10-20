"""Valida um ciclo de aprendizado com um peso e dados artificiais na GPU."""

import torch


def main():
    entrada = torch.tensor(1.0, device="cuda")
    alvo = torch.tensor(2.0, device="cuda")
    peso = torch.nn.Parameter(torch.tensor(0.0, device="cuda"))
    otimizador = torch.optim.SGD([peso], lr=0.1)

    # A previsao e entrada * peso. Queremos aproximar o resultado do alvo 2.
    previsao = entrada * peso
    erro = (previsao - alvo).square()
    peso_inicial = peso.item()
    erro_inicial = erro.item()

    otimizador.zero_grad()
    erro.backward()
    if peso.grad is None or not torch.isfinite(peso.grad).item():
        raise RuntimeError("O peso nao recebeu um gradiente valido.")
    gradiente = peso.grad.item()
    otimizador.step()

    # Medimos novamente apos a atualizacao, sem construir outro grafo.
    with torch.no_grad():
        erro_final = ((entrada * peso - alvo).square()).item()
    peso_final = peso.item()

    print("GPU:", torch.cuda.get_device_name(entrada.device))
    print("Dispositivo:", entrada.device)
    print(f"Peso inicial: {peso_inicial:.6f}")
    print(f"Erro inicial: {erro_inicial:.6f}")
    print(f"Gradiente: {gradiente:.6f}")
    print(f"Peso atualizado: {peso_final:.6f}")
    print(f"Erro apos o ajuste: {erro_final:.6f}")

    if not torch.isfinite(peso).item() or not torch.isfinite(torch.tensor(erro_final)).item():
        raise RuntimeError("A atualizacao produziu um valor nao finito.")
    if peso_final == peso_inicial or not erro_final < erro_inicial:
        raise RuntimeError("O peso nao mudou ou o erro nao diminuiu.")
    print("Ciclo minimo de aprendizado: OK")


if __name__ == "__main__":
    main()
