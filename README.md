# ⟠ Ethereum Study Hub

Plataforma local para estudar a engenharia da blockchain Ethereum, explorando o código-fonte dos principais clientes e EIPs.

## 🚀 Como rodar

### Pré-requisitos
- [Node.js](https://nodejs.org/) instalado

### Iniciar o servidor

```bash
node ethereum_study_mcp/server.js 8080
```

Acesse: **http://localhost:8080**

## 📚 Funcionalidades

- **Explorer** — Busca no código-fonte dos repositórios (go-ethereum, EIPs)
- **Módulos** — Navegação pelos módulos principais do Geth (core, EVM, crypto, p2p...)
- **EIPs** — Visualização das Ethereum Improvement Proposals por categoria
- **Guia de Estudo** — Roteiro estruturado para aprender Ethereum do zero
- **Painel de Código** — Visualizador com syntax highlighting, números de linha e cópia

## 🗂️ Estrutura

```
ethereum_study_mcp/
├── server.js      # Servidor HTTP Node.js
├── server.py      # Servidor HTTP Python (alternativo)
├── index.html     # Interface principal
├── styles.css     # Estilos (tema dark GitHub)
└── app.js         # Lógica do frontend
```

## 🔧 Repositórios locais suportados

Para funcionar completamente, clone os repositórios abaixo na raiz do projeto:

| Repositório | Descrição |
|---|---|
| `go-ethereum-master/` | Cliente Ethereum em Go (Geth) |
| `EIP/` | Ethereum Improvement Proposals |

## 📖 Tópicos de Estudo

1. **Fundamentos** — Criptografia, Keccak256, secp256k1, Merkle Patricia Trie
2. **EVM** — Opcodes, gas, interpretador, stack e memória
3. **Consenso** — Proof of Stake, Beacon Chain, Engine API
4. **Networking** — devp2p, node discovery, sincronização

---

Feito para estudar a engenharia da blockchain Ethereum 🔗
