"""
Ethereum Study MCP Server
Servidor para estudar a engenharia da blockchain Ethereum usando os repositórios locais.
"""

import os
import json
import re
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import threading

# Caminhos dos repositórios
BASE_DIR = Path(__file__).parent.parent
REPOS = {
    "go-ethereum": BASE_DIR / "go-ethereum-master",
    "eips": BASE_DIR / "EIP",
    "lighthouse": BASE_DIR / "lighthouse-stable", 
    "nethermind": BASE_DIR / "nethermind-master",
    "teku": BASE_DIR / "teku-master",
    "solidity-examples": BASE_DIR / "solidity-examples-master"
}

# Módulos importantes do go-ethereum para estudo
GETH_MODULES = {
    "core": "Núcleo da blockchain - blocos, transações, state",
    "consensus": "Algoritmos de consenso (PoW/PoS)",
    "crypto": "Criptografia - hashes, assinaturas, curvas elípticas",
    "p2p": "Rede peer-to-peer - devp2p, discovery",
    "trie": "Merkle Patricia Trie - estrutura de dados",
    "rlp": "RLP encoding - serialização",
    "eth": "Protocolo Ethereum - sync, handlers",
    "evm": "Ethereum Virtual Machine (em core/vm)",
    "accounts": "Gerenciamento de contas e keystores",
    "rpc": "JSON-RPC API"
}

def get_file_content(filepath):
    """Lê conteúdo de um arquivo."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except:
        return None

def search_in_repo(repo_path, pattern, extensions=None):
    """Busca padrão em arquivos do repositório."""
    results = []
    if extensions is None:
        extensions = ['.go', '.md', '.py', '.sol', '.rs', '.java', '.cs']
    
    for root, dirs, files in os.walk(repo_path):
        # Ignorar pastas de build/vendor
        dirs[:] = [d for d in dirs if d not in ['vendor', 'node_modules', '.git', 'build']]
        
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                filepath = os.path.join(root, file)
                content = get_file_content(filepath)
                if content and re.search(pattern, content, re.IGNORECASE):
                    rel_path = os.path.relpath(filepath, repo_path)
                    results.append(rel_path)
                    if len(results) >= 50:
                        return results
    return results


def get_eip_info(eip_number):
    """Obtém informações de um EIP específico."""
    eip_path = REPOS["eips"] / "EIPS" / f"eip-{eip_number}.md"
    if eip_path.exists():
        content = get_file_content(eip_path)
        # Extrair metadados do frontmatter
        if content:
            lines = content.split('\n')
            metadata = {}
            in_frontmatter = False
            body_start = 0
            
            for i, line in enumerate(lines):
                if line.strip() == '---':
                    if not in_frontmatter:
                        in_frontmatter = True
                    else:
                        body_start = i + 1
                        break
                elif in_frontmatter and ':' in line:
                    key, val = line.split(':', 1)
                    metadata[key.strip()] = val.strip()
            
            return {
                "number": eip_number,
                "metadata": metadata,
                "content": '\n'.join(lines[body_start:])[:5000]
            }
    return None

def list_eips_by_category():
    """Lista EIPs por categoria."""
    eips_dir = REPOS["eips"] / "EIPS"
    categories = {"Core": [], "ERC": [], "Networking": [], "Interface": [], "Meta": [], "Informational": []}
    
    for eip_file in eips_dir.glob("eip-*.md"):
        content = get_file_content(eip_file)
        if content:
            # Extrair categoria
            match = re.search(r'category:\s*(\w+)', content, re.IGNORECASE)
            if match:
                cat = match.group(1)
                eip_num = eip_file.stem.replace('eip-', '')
                title_match = re.search(r'title:\s*(.+)', content)
                title = title_match.group(1) if title_match else "Unknown"
                
                if cat in categories:
                    categories[cat].append({"number": eip_num, "title": title})
    
    return categories

def get_geth_module_files(module_name):
    """Lista arquivos de um módulo do go-ethereum."""
    module_path = REPOS["go-ethereum"] / module_name
    if not module_path.exists():
        return []
    
    files = []
    for f in module_path.rglob("*.go"):
        rel_path = f.relative_to(REPOS["go-ethereum"])
        files.append(str(rel_path))
    return files[:100]

# HTML da interface web
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ethereum Study Hub</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { 
            font-family: 'Segoe UI', system-ui, sans-serif; 
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #e0e0e0; 
            min-height: 100vh;
        }
        .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
        header { 
            text-align: center; 
            padding: 40px 20px;
            background: rgba(255,255,255,0.05);
            border-radius: 16px;
            margin-bottom: 30px;
        }
        h1 { 
            font-size: 2.5em; 
            background: linear-gradient(90deg, #627eea, #00d4ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }
        .subtitle { color: #888; font-size: 1.1em; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
        .card {
            background: rgba(255,255,255,0.05);
            border-radius: 12px;
            padding: 24px;
            border: 1px solid rgba(255,255,255,0.1);
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .card:hover { 
            transform: translateY(-4px); 
            box-shadow: 0 8px 30px rgba(98, 126, 234, 0.2);
        }
        .card h2 { 
            color: #627eea; 
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .card h2 .icon { font-size: 1.5em; }
        .module-list { list-style: none; }
        .module-list li {
            padding: 12px;
            margin: 8px 0;
            background: rgba(0,0,0,0.2);
            border-radius: 8px;
            cursor: pointer;
            transition: background 0.2s;
        }
        .module-list li:hover { background: rgba(98, 126, 234, 0.2); }
        .module-name { font-weight: bold; color: #00d4ff; }
        .module-desc { font-size: 0.85em; color: #888; margin-top: 4px; }
        .search-box {
            width: 100%;
            padding: 14px 20px;
            border: none;
            border-radius: 8px;
            background: rgba(0,0,0,0.3);
            color: #fff;
            font-size: 1em;
            margin-bottom: 15px;
        }
        .search-box:focus { outline: 2px solid #627eea; }
        .btn {
            display: inline-block;
            padding: 10px 20px;
            background: linear-gradient(90deg, #627eea, #00d4ff);
            color: #fff;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-weight: bold;
            transition: opacity 0.2s;
        }
        .btn:hover { opacity: 0.9; }
        #results {
            background: rgba(0,0,0,0.3);
            border-radius: 8px;
            padding: 15px;
            max-height: 400px;
            overflow-y: auto;
            display: none;
        }
        #results.active { display: block; }
        .result-item {
            padding: 8px;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            font-family: monospace;
            font-size: 0.9em;
        }
        .eip-item {
            display: flex;
            justify-content: space-between;
            padding: 8px 12px;
            background: rgba(0,0,0,0.2);
            border-radius: 6px;
            margin: 6px 0;
        }
        .eip-num { color: #627eea; font-weight: bold; }
        .stats { display: flex; gap: 20px; justify-content: center; margin-top: 20px; }
        .stat { text-align: center; }
        .stat-value { font-size: 2em; color: #00d4ff; font-weight: bold; }
        .stat-label { color: #888; font-size: 0.9em; }
        pre {
            background: #0d1117;
            padding: 15px;
            border-radius: 8px;
            overflow-x: auto;
            font-size: 0.85em;
        }
        code { color: #79c0ff; }
        .tabs { display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }
        .tab {
            padding: 8px 16px;
            background: rgba(255,255,255,0.1);
            border-radius: 20px;
            cursor: pointer;
            transition: background 0.2s;
        }
        .tab.active, .tab:hover { background: #627eea; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>⟠ Ethereum Study Hub</h1>
            <p class="subtitle">Explore a engenharia da blockchain Ethereum</p>
            <div class="stats">
                <div class="stat">
                    <div class="stat-value" id="eip-count">800+</div>
                    <div class="stat-label">EIPs</div>
                </div>
                <div class="stat">
                    <div class="stat-value">10</div>
                    <div class="stat-label">Módulos Core</div>
                </div>
                <div class="stat">
                    <div class="stat-value">5</div>
                    <div class="stat-label">Repositórios</div>
                </div>
            </div>
        </header>

        <div class="grid">
            <div class="card">
                <h2><span class="icon">🔍</span> Buscar no Código</h2>
                <input type="text" class="search-box" id="search-input" placeholder="Ex: merkle, keccak, rlp...">
                <select class="search-box" id="repo-select">
                    <option value="go-ethereum">go-ethereum (Geth)</option>
                    <option value="eips">EIPs</option>
                    <option value="lighthouse">Lighthouse (Rust)</option>
                    <option value="nethermind">Nethermind (C#)</option>
                    <option value="teku">Teku (Java)</option>
                </select>
                <button class="btn" onclick="search()">Buscar</button>
                <div id="results"></div>
            </div>

            <div class="card">
                <h2><span class="icon">📦</span> Módulos go-ethereum</h2>
                <ul class="module-list" id="modules-list"></ul>
            </div>

            <div class="card">
                <h2><span class="icon">📜</span> EIPs Importantes</h2>
                <div class="tabs" id="eip-tabs"></div>
                <div id="eip-list"></div>
            </div>

            <div class="card">
                <h2><span class="icon">📖</span> Guia de Estudo</h2>
                <ul class="module-list">
                    <li onclick="showGuide('basics')">
                        <div class="module-name">1. Fundamentos</div>
                        <div class="module-desc">Hashes, assinaturas, Merkle trees</div>
                    </li>
                    <li onclick="showGuide('evm')">
                        <div class="module-name">2. EVM</div>
                        <div class="module-desc">Opcodes, gas, execução</div>
                    </li>
                    <li onclick="showGuide('consensus')">
                        <div class="module-name">3. Consenso</div>
                        <div class="module-desc">PoS, Casper, finality</div>
                    </li>
                    <li onclick="showGuide('p2p')">
                        <div class="module-name">4. Networking</div>
                        <div class="module-desc">devp2p, discovery, gossip</div>
                    </li>
                </ul>
            </div>
        </div>
    </div>

    <script>
        const modules = MODULES_JSON;
        const importantEIPs = {
            "Core": [
                {number: "1559", title: "Fee market change"},
                {number: "4844", title: "Proto-Danksharding"},
                {number: "4895", title: "Beacon chain withdrawals"},
                {number: "2930", title: "Access lists"},
                {number: "3675", title: "The Merge"}
            ],
            "ERC": [
                {number: "20", title: "Token Standard"},
                {number: "721", title: "NFT Standard"},
                {number: "1155", title: "Multi Token"},
                {number: "4337", title: "Account Abstraction"},
                {number: "6551", title: "Token Bound Accounts"}
            ]
        };

        // Renderizar módulos
        const modulesList = document.getElementById('modules-list');
        for (const [name, desc] of Object.entries(modules)) {
            const li = document.createElement('li');
            li.innerHTML = `<div class="module-name">${name}/</div><div class="module-desc">${desc}</div>`;
            li.onclick = () => exploreModule(name);
            modulesList.appendChild(li);
        }

        // Renderizar tabs de EIPs
        const tabsContainer = document.getElementById('eip-tabs');
        const eipList = document.getElementById('eip-list');
        
        Object.keys(importantEIPs).forEach((cat, i) => {
            const tab = document.createElement('div');
            tab.className = 'tab' + (i === 0 ? ' active' : '');
            tab.textContent = cat;
            tab.onclick = () => showEIPCategory(cat, tab);
            tabsContainer.appendChild(tab);
        });
        showEIPCategory('Core', tabsContainer.firstChild);

        function showEIPCategory(cat, tabEl) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            tabEl.classList.add('active');
            eipList.innerHTML = importantEIPs[cat].map(eip => 
                `<div class="eip-item" onclick="loadEIP(${eip.number})">
                    <span class="eip-num">EIP-${eip.number}</span>
                    <span>${eip.title}</span>
                </div>`
            ).join('');
        }

        async function search() {
            const query = document.getElementById('search-input').value;
            const repo = document.getElementById('repo-select').value;
            const results = document.getElementById('results');
            
            results.innerHTML = 'Buscando...';
            results.classList.add('active');
            
            try {
                const res = await fetch(`/api/search?q=${encodeURIComponent(query)}&repo=${repo}`);
                const data = await res.json();
                
                if (data.files && data.files.length > 0) {
                    results.innerHTML = data.files.map(f => 
                        `<div class="result-item" onclick="loadFile('${repo}', '${f}')">${f}</div>`
                    ).join('');
                } else {
                    results.innerHTML = '<div class="result-item">Nenhum resultado encontrado</div>';
                }
            } catch (e) {
                results.innerHTML = '<div class="result-item">Erro na busca</div>';
            }
        }

        async function exploreModule(name) {
            const results = document.getElementById('results');
            results.classList.add('active');
            results.innerHTML = 'Carregando arquivos...';
            
            try {
                const res = await fetch(`/api/module/${name}`);
                const data = await res.json();
                results.innerHTML = `<h3 style="margin-bottom:10px">📁 ${name}/</h3>` +
                    data.files.slice(0, 30).map(f => 
                        `<div class="result-item" onclick="loadFile('go-ethereum', '${f}')">${f}</div>`
                    ).join('');
            } catch (e) {
                results.innerHTML = 'Erro ao carregar módulo';
            }
        }

        async function loadEIP(num) {
            const results = document.getElementById('results');
            results.classList.add('active');
            results.innerHTML = 'Carregando EIP...';
            
            try {
                const res = await fetch(`/api/eip/${num}`);
                const data = await res.json();
                if (data.metadata) {
                    results.innerHTML = `
                        <h3>EIP-${num}: ${data.metadata.title || ''}</h3>
                        <p><strong>Status:</strong> ${data.metadata.status || 'N/A'}</p>
                        <p><strong>Tipo:</strong> ${data.metadata.type || 'N/A'}</p>
                        <p><strong>Categoria:</strong> ${data.metadata.category || 'N/A'}</p>
                        <hr style="margin: 15px 0; border-color: #333">
                        <pre>${data.content.substring(0, 2000)}...</pre>
                    `;
                }
            } catch (e) {
                results.innerHTML = 'Erro ao carregar EIP';
            }
        }

        async function loadFile(repo, filepath) {
            const results = document.getElementById('results');
            results.innerHTML = 'Carregando arquivo...';
            
            try {
                const res = await fetch(`/api/file?repo=${repo}&path=${encodeURIComponent(filepath)}`);
                const data = await res.json();
                results.innerHTML = `<h3>📄 ${filepath}</h3><pre><code>${escapeHtml(data.content.substring(0, 5000))}</code></pre>`;
            } catch (e) {
                results.innerHTML = 'Erro ao carregar arquivo';
            }
        }

        function showGuide(topic) {
            const guides = {
                basics: `<h3>🔐 Fundamentos Criptográficos</h3>
                    <p>Arquivos para estudar em go-ethereum:</p>
                    <ul>
                        <li><code>crypto/crypto.go</code> - Funções principais</li>
                        <li><code>crypto/secp256k1/</code> - Curva elíptica</li>
                        <li><code>common/types.go</code> - Hash, Address</li>
                        <li><code>trie/</code> - Merkle Patricia Trie</li>
                    </ul>`,
                evm: `<h3>⚙️ Ethereum Virtual Machine</h3>
                    <p>Arquivos para estudar:</p>
                    <ul>
                        <li><code>core/vm/evm.go</code> - EVM principal</li>
                        <li><code>core/vm/opcodes.go</code> - Todos os opcodes</li>
                        <li><code>core/vm/interpreter.go</code> - Interpretador</li>
                        <li><code>core/vm/gas_table.go</code> - Custos de gas</li>
                    </ul>`,
                consensus: `<h3>🔗 Consenso</h3>
                    <p>Arquivos para estudar:</p>
                    <ul>
                        <li><code>consensus/beacon/</code> - Proof of Stake</li>
                        <li><code>consensus/ethash/</code> - PoW (legado)</li>
                        <li><code>beacon/</code> - Engine API</li>
                    </ul>`,
                p2p: `<h3>🌐 Networking</h3>
                    <p>Arquivos para estudar:</p>
                    <ul>
                        <li><code>p2p/server.go</code> - Servidor P2P</li>
                        <li><code>p2p/discover/</code> - Node discovery</li>
                        <li><code>eth/protocols/</code> - Protocolos eth</li>
                    </ul>`
            };
            document.getElementById('results').innerHTML = guides[topic] || '';
            document.getElementById('results').classList.add('active');
        }

        function escapeHtml(text) {
            return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
        }

        document.getElementById('search-input').addEventListener('keypress', e => {
            if (e.key === 'Enter') search();
        });
    </script>
</body>
</html>'''


class EthereumStudyHandler(SimpleHTTPRequestHandler):
    """Handler HTTP para a interface de estudo."""
    
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        
        if path == '/' or path == '/index.html':
            self.send_html()
        elif path == '/api/search':
            self.handle_search(query)
        elif path.startswith('/api/module/'):
            module = path.split('/')[-1]
            self.handle_module(module)
        elif path.startswith('/api/eip/'):
            eip_num = path.split('/')[-1]
            self.handle_eip(eip_num)
        elif path == '/api/file':
            self.handle_file(query)
        elif path == '/api/eips':
            self.handle_eips_list()
        else:
            self.send_error(404)
    
    def send_html(self):
        """Envia a página HTML principal."""
        html = HTML_TEMPLATE.replace('MODULES_JSON', json.dumps(GETH_MODULES))
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def send_json(self, data):
        """Envia resposta JSON."""
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def handle_search(self, query):
        """Busca padrão nos repositórios."""
        q = query.get('q', [''])[0]
        repo = query.get('repo', ['go-ethereum'])[0]
        
        if not q or repo not in REPOS:
            self.send_json({"files": [], "error": "Invalid query"})
            return
        
        files = search_in_repo(REPOS[repo], q)
        self.send_json({"files": files, "query": q, "repo": repo})
    
    def handle_module(self, module):
        """Lista arquivos de um módulo."""
        files = get_geth_module_files(module)
        self.send_json({"module": module, "files": files})
    
    def handle_eip(self, eip_num):
        """Retorna informações de um EIP."""
        info = get_eip_info(eip_num)
        if info:
            self.send_json(info)
        else:
            self.send_json({"error": "EIP not found"})
    
    def handle_file(self, query):
        """Retorna conteúdo de um arquivo."""
        repo = query.get('repo', [''])[0]
        filepath = query.get('path', [''])[0]
        
        if repo not in REPOS:
            self.send_json({"error": "Invalid repo"})
            return
        
        full_path = REPOS[repo] / filepath
        content = get_file_content(full_path)
        
        if content:
            self.send_json({"path": filepath, "content": content[:10000]})
        else:
            self.send_json({"error": "File not found"})
    
    def handle_eips_list(self):
        """Lista EIPs por categoria."""
        categories = list_eips_by_category()
        self.send_json(categories)
    
    def log_message(self, format, *args):
        """Silencia logs padrão."""
        pass


def run_server(port=8080):
    """Inicia o servidor HTTP."""
    server = HTTPServer(('localhost', port), EthereumStudyHandler)
    print(f"""
Ethereum Study Hub
==================

Servidor rodando em: http://localhost:{port}

Repositórios disponíveis:
• go-ethereum (Geth) - Cliente principal
• EIPs - Propostas de melhoria
• Lighthouse - Cliente Rust
• Nethermind - Cliente C#
• Teku - Cliente Java

Pressione Ctrl+C para parar
    """)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Servidor encerrado.")
        server.shutdown()


if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_server(port)
