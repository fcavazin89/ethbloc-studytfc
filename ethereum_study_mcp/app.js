// Ethereum Study Hub - Frontend JavaScript

const GETH_MODULES = {
    "core": "Núcleo da blockchain - blocos, transações, state",
    "consensus": "Algoritmos de consenso (PoW/PoS)",
    "crypto": "Criptografia - hashes, assinaturas, curvas elípticas",
    "p2p": "Rede peer-to-peer - devp2p, discovery",
    "trie": "Merkle Patricia Trie - estrutura de dados",
    "rlp": "RLP encoding - serialização",
    "eth": "Protocolo Ethereum - sync, handlers",
    "core/vm": "Ethereum Virtual Machine",
    "accounts": "Gerenciamento de contas e keystores",
    "rpc": "JSON-RPC API"
};

const IMPORTANT_EIPS = {
    "Core": [
        {number: "1559", title: "Fee market change for ETH 1.0 chain"},
        {number: "4844", title: "Shard Blob Transactions (Proto-Danksharding)"},
        {number: "4895", title: "Beacon chain push withdrawals"},
        {number: "2930", title: "Optional access lists"},
        {number: "3675", title: "Upgrade consensus to Proof-of-Stake"}
    ],
    "ERC": [
        {number: "20", title: "Token Standard"},
        {number: "721", title: "Non-Fungible Token Standard"},
        {number: "1155", title: "Multi Token Standard"},
        {number: "4337", title: "Account Abstraction"},
        {number: "6551", title: "Non-fungible Token Bound Accounts"}
    ],
    "Networking": [
        {number: "8", title: "devp2p Forward Compatibility"},
        {number: "627", title: "Whisper Specification"},
        {number: "778", title: "Ethereum Node Records (ENR)"}
    ]
};

// Navigation
function showSection(sectionId) {
    document.querySelectorAll('.content-section').forEach(s => s.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    
    document.getElementById(sectionId).classList.add('active');
    event.target.closest('.nav-item').classList.add('active');
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initModules();
    initEIPs();
    
    // Enter key on search
    document.getElementById('search-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') search();
    });
});

// Modules
function initModules() {
    const grid = document.getElementById('modules-grid');
    
    for (const [name, desc] of Object.entries(GETH_MODULES)) {
        const card = document.createElement('div');
        card.className = 'module-card';
        card.innerHTML = `
            <h3>📦 ${name}/</h3>
            <p>${desc}</p>
        `;
        card.onclick = () => exploreModule(name);
        grid.appendChild(card);
    }
}

// EIPs
function initEIPs() {
    const tabsContainer = document.getElementById('eip-tabs');
    const eipsList = document.getElementById('eips-list');
    
    Object.keys(IMPORTANT_EIPS).forEach((category, i) => {
        const tab = document.createElement('div');
        tab.className = 'tab' + (i === 0 ? ' active' : '');
        tab.textContent = category;
        tab.onclick = () => showEIPCategory(category, tab);
        tabsContainer.appendChild(tab);
    });
    
    showEIPCategory('Core', tabsContainer.firstChild);
}

function showEIPCategory(category, tabEl) {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    tabEl.classList.add('active');
    
    const eipsList = document.getElementById('eips-list');
    eipsList.innerHTML = IMPORTANT_EIPS[category].map(eip => `
        <div class="eip-card" onclick="loadEIP(${eip.number})">
            <span class="eip-number">EIP-${eip.number}</span>
            <span class="eip-title">${eip.title}</span>
        </div>
    `).join('');
}

// Search
async function search() {
    const query = document.getElementById('search-input').value.trim();
    const repo = document.getElementById('repo-select').value;
    const resultsGrid = document.getElementById('search-results');
    
    if (!query) {
        resultsGrid.innerHTML = '<p style="color: var(--text-secondary);">Digite algo para buscar</p>';
        return;
    }
    
    resultsGrid.innerHTML = '<p style="color: var(--text-secondary);">Buscando...</p>';
    
    try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(query)}&repo=${repo}`);
        const data = await res.json();
        
        if (data.files && data.files.length > 0) {
            resultsGrid.innerHTML = data.files.map(file => `
                <div class="result-card" onclick="loadFile('${repo}', '${file}')">
                    <div class="file-path">${file}</div>
                </div>
            `).join('');
        } else {
            resultsGrid.innerHTML = '<p style="color: var(--text-secondary);">Nenhum resultado encontrado</p>';
        }
    } catch (e) {
        resultsGrid.innerHTML = '<p style="color: var(--accent-red);">Erro na busca</p>';
    }
}

// Explore Module
async function exploreModule(moduleName) {
    const resultsGrid = document.getElementById('search-results');
    resultsGrid.innerHTML = '<p style="color: var(--text-secondary);">Carregando arquivos...</p>';
    
    // Switch to explorer section
    document.getElementById('explorer').classList.add('active');
    document.getElementById('modules').classList.remove('active');
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.querySelector('.nav-item').classList.add('active');
    
    try {
        const res = await fetch(`/api/module/${moduleName}`);
        const data = await res.json();
        
        if (data.files && data.files.length > 0) {
            resultsGrid.innerHTML = `
                <div style="grid-column: 1/-1; margin-bottom: 20px;">
                    <h3 style="color: var(--accent-purple);">📦 ${moduleName}/ (${data.files.length} arquivos)</h3>
                </div>
            ` + data.files.slice(0, 50).map(file => `
                <div class="result-card" onclick="loadFile('go-ethereum', '${file}')">
                    <div class="file-path">${file}</div>
                </div>
            `).join('');
        } else {
            resultsGrid.innerHTML = '<p style="color: var(--text-secondary);">Nenhum arquivo encontrado</p>';
        }
    } catch (e) {
        resultsGrid.innerHTML = '<p style="color: var(--accent-red);">Erro ao carregar módulo</p>';
    }
}

// Load EIP
async function loadEIP(eipNumber) {
    try {
        const res = await fetch(`/api/eip/${eipNumber}`);
        const data = await res.json();
        
        if (data && data.metadata) {
            openCodePanel(`EIP-${eipNumber}: ${data.metadata.title || 'Untitled'}`, data.content, 'md');
        }
    } catch (e) {
        console.error('Error loading EIP:', e);
    }
}

// Load File
async function loadFile(repo, filepath) {
    try {
        const res = await fetch(`/api/file?repo=${repo}&path=${encodeURIComponent(filepath)}`);
        const data = await res.json();
        
        if (data && data.content) {
            const extension = filepath.split('.').pop();
            openCodePanel(filepath, data.content, extension);
        }
    } catch (e) {
        console.error('Error loading file:', e);
    }
}

// Code Panel
function openCodePanel(filename, content, extension) {
    const panel = document.getElementById('codePanel');
    const fileNameEl = document.getElementById('fileName');
    const statsEl = document.getElementById('codeStats');
    const contentEl = document.getElementById('codePanelContent');
    
    fileNameEl.textContent = filename;
    
    const lines = content.split('\n');
    const fileSize = new Blob([content]).size;
    
    statsEl.innerHTML = `
        <div class="code-stat"><strong>${lines.length}</strong> linhas</div>
        <div class="code-stat"><strong>${(fileSize / 1024).toFixed(1)}</strong> KB</div>
        <div class="code-stat"><strong>.${extension}</strong> arquivo</div>
    `;
    
    const highlighted = syntaxHighlight(content, extension);
    const numberedLines = highlighted.split('\n').map((line, i) => `
        <div class="code-line">
            <span class="line-number">${i + 1}</span>
            <span class="line-content">${line}</span>
        </div>
    `).join('');
    
    contentEl.innerHTML = `<div class="code-content">${numberedLines}</div>`;
    
    // Save for copy
    window.currentCode = content;
    
    panel.classList.add('open');
}

function closeCodePanel() {
    document.getElementById('codePanel').classList.remove('open');
}

function copyCode() {
    if (window.currentCode) {
        navigator.clipboard.writeText(window.currentCode).then(() => {
            const btn = event.target;
            const original = btn.textContent;
            btn.textContent = '✓';
            btn.style.background = 'var(--accent-green)';
            setTimeout(() => {
                btn.textContent = original;
                btn.style.background = '';
            }, 2000);
        });
    }
}

// Syntax Highlighting
function syntaxHighlight(code, extension) {
    let highlighted = escapeHtml(code);
    
    if (extension === 'go') {
        highlighted = highlighted
            .replace(/\b(package|import|func|type|struct|interface|const|var|if|else|for|range|return|defer|go|chan|select|case|default|switch|break|continue|map)\b/g, '<span class="syntax-keyword">$1</span>')
            .replace(/\b(\d+)\b/g, '<span class="syntax-number">$1</span>')
            .replace(/"([^"]*)"/g, '<span class="syntax-string">"$1"</span>')
            .replace(/\/\/(.*)$/gm, '<span class="syntax-comment">//$1</span>')
            .replace(/\/\*([\s\S]*?)\*\//g, '<span class="syntax-comment">/*$1*/</span>');
    } else if (extension === 'md') {
        highlighted = highlighted
            .replace(/^(#{1,6})\s+(.*)$/gm, '<span class="syntax-keyword">$1</span> <strong>$2</strong>')
            .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
            .replace(/\*([^*]+)\*/g, '<em>$1</em>')
            .replace(/`([^`]+)`/g, '<span class="syntax-string">`$1`</span>');
    }
    
    return highlighted;
}

function escapeHtml(text) {
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}

// Guide
function showGuide(topic) {
    const guides = {
        basics: `
            <h3>🔐 Fundamentos Criptográficos</h3>
            <p style="color: var(--text-secondary); margin-bottom: 20px;">
                Comece estudando os blocos de construção fundamentais da blockchain Ethereum.
            </p>
            <ul>
                <li><code>crypto/crypto.go</code> - Funções criptográficas principais (Keccak256, ECDSA)</li>
                <li><code>crypto/secp256k1/</code> - Implementação da curva elíptica secp256k1</li>
                <li><code>common/types.go</code> - Tipos básicos: Hash, Address, Bloom</li>
                <li><code>trie/trie.go</code> - Merkle Patricia Trie implementation</li>
                <li><code>rlp/encode.go</code> - Recursive Length Prefix encoding</li>
            </ul>
        `,
        evm: `
            <h3>⚙️ Ethereum Virtual Machine</h3>
            <p style="color: var(--text-secondary); margin-bottom: 20px;">
                Entenda como o código é executado na blockchain Ethereum.
            </p>
            <ul>
                <li><code>core/vm/evm.go</code> - EVM principal e contexto de execução</li>
                <li><code>core/vm/opcodes.go</code> - Definição de todos os opcodes</li>
                <li><code>core/vm/interpreter.go</code> - Interpretador de bytecode</li>
                <li><code>core/vm/gas_table.go</code> - Tabela de custos de gas</li>
                <li><code>core/vm/stack.go</code> - Implementação da stack</li>
                <li><code>core/vm/memory.go</code> - Gerenciamento de memória</li>
            </ul>
        `,
        consensus: `
            <h3>🔗 Mecanismo de Consenso</h3>
            <p style="color: var(--text-secondary); margin-bottom: 20px;">
                Aprenda como a rede chega a acordo sobre o estado da blockchain.
            </p>
            <ul>
                <li><code>consensus/beacon/</code> - Proof of Stake (Beacon Chain)</li>
                <li><code>consensus/ethash/</code> - Proof of Work (legado)</li>
                <li><code>beacon/engine/</code> - Engine API para comunicação CL/EL</li>
                <li><code>core/forkchoice/</code> - Algoritmo de escolha de fork</li>
            </ul>
        `,
        p2p: `
            <h3>🌐 Rede P2P e Sincronização</h3>
            <p style="color: var(--text-secondary); margin-bottom: 20px;">
                Descubra como os nós se comunicam e sincronizam dados.
            </p>
            <ul>
                <li><code>p2p/server.go</code> - Servidor P2P principal</li>
                <li><code>p2p/discover/</code> - Protocolo de descoberta de nós</li>
                <li><code>eth/protocols/eth/</code> - Protocolo ETH wire</li>
                <li><code>eth/downloader/</code> - Sincronização de blockchain</li>
                <li><code>p2p/enode/</code> - Ethereum Node Records</li>
            </ul>
        `
    };
    
    const guideContent = document.getElementById('guide-content');
    guideContent.innerHTML = guides[topic] || '';
    guideContent.classList.add('active');
}
