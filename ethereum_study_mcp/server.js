/**
 * Ethereum Study Hub - Node.js Server
 * Servidor para estudar a engenharia da blockchain Ethereum
 */

const http = require('http');
const fs = require('fs');
const path = require('path');
const url = require('url');

const PORT = process.argv[2] || 8080;
const BASE_DIR = path.join(__dirname, '..');

const REPOS = {
    "go-ethereum": path.join(BASE_DIR, "go-ethereum-master"),
    "eips": path.join(BASE_DIR, "EIP"),
};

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

function getFileContent(filepath) {
    try {
        return fs.readFileSync(filepath, 'utf-8');
    } catch (e) {
        return null;
    }
}

function searchInRepo(repoPath, pattern, extensions = ['.go', '.md', '.py', '.sol', '.rs']) {
    const results = [];
    const regex = new RegExp(pattern, 'i');
    
    function walk(dir, baseDir) {
        if (results.length >= 50) return;
        
        try {
            const files = fs.readdirSync(dir);
            
            for (const file of files) {
                if (results.length >= 50) break;
                
                const filepath = path.join(dir, file);
                const stat = fs.statSync(filepath);
                
                if (stat.isDirectory()) {
                    if (!['vendor', 'node_modules', '.git', 'build'].includes(file)) {
                        walk(filepath, baseDir);
                    }
                } else if (extensions.some(ext => file.endsWith(ext))) {
                    const content = getFileContent(filepath);
                    if (content && regex.test(content)) {
                        results.push(path.relative(baseDir, filepath).replace(/\\/g, '/'));
                    }
                }
            }
        } catch (e) {}
    }
    
    walk(repoPath, repoPath);
    return results;
}

function getEIPInfo(eipNumber) {
    const eipPath = path.join(REPOS.eips, 'EIPS', `eip-${eipNumber}.md`);
    if (!fs.existsSync(eipPath)) return null;
    
    const content = getFileContent(eipPath);
    if (!content) return null;
    
    const lines = content.split('\n');
    const metadata = {};
    let inFrontmatter = false;
    let bodyStart = 0;
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        if (line === '---') {
            if (!inFrontmatter) {
                inFrontmatter = true;
            } else {
                bodyStart = i + 1;
                break;
            }
        } else if (inFrontmatter && line.includes(':')) {
            const [key, ...val] = line.split(':');
            metadata[key.trim()] = val.join(':').trim();
        }
    }
    
    return {
        number: eipNumber,
        metadata,
        content: lines.slice(bodyStart).join('\n')
    };
}

function getGethModuleFiles(moduleName) {
    const modulePath = path.join(REPOS["go-ethereum"], moduleName);
    if (!fs.existsSync(modulePath)) return [];
    
    const files = [];
    
    function walk(dir, baseDir) {
        if (files.length >= 100) return;
        try {
            const items = fs.readdirSync(dir);
            for (const item of items) {
                if (files.length >= 100) break;
                const itemPath = path.join(dir, item);
                const stat = fs.statSync(itemPath);
                if (stat.isDirectory()) {
                    walk(itemPath, baseDir);
                } else if (item.endsWith('.go')) {
                    files.push(path.relative(baseDir, itemPath).replace(/\\/g, '/'));
                }
            }
        } catch (e) {}
    }
    
    walk(modulePath, REPOS["go-ethereum"]);
    return files;
}


const server = http.createServer((req, res) => {
    const parsedUrl = url.parse(req.url, true);
    const pathname = parsedUrl.pathname;
    const query = parsedUrl.query;

    res.setHeader('Access-Control-Allow-Origin', '*');

    // Serve HTML
    if (pathname === '/' || pathname === '/index.html') {
        const html = getFileContent(path.join(__dirname, 'index.html'));
        res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
        res.end(html);
    }
    // Serve CSS
    else if (pathname === '/styles.css') {
        const css = getFileContent(path.join(__dirname, 'styles.css'));
        res.writeHead(200, { 'Content-Type': 'text/css; charset=utf-8' });
        res.end(css);
    }
    // Serve JS
    else if (pathname === '/app.js') {
        const js = getFileContent(path.join(__dirname, 'app.js'));
        res.writeHead(200, { 'Content-Type': 'application/javascript; charset=utf-8' });
        res.end(js);
    }
    // API: Search
    else if (pathname === '/api/search') {
        const q = query.q || '';
        const repo = query.repo || 'go-ethereum';
        
        if (!q || !REPOS[repo]) {
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ files: [], error: 'Invalid query' }));
            return;
        }
        
        const files = searchInRepo(REPOS[repo], q);
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ files, query: q, repo }));
    }
    // API: Module files
    else if (pathname.startsWith('/api/module/')) {
        const module = pathname.split('/').pop();
        const files = getGethModuleFiles(module);
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ module, files }));
    }
    // API: EIP info
    else if (pathname.startsWith('/api/eip/')) {
        const eipNum = pathname.split('/').pop();
        const info = getEIPInfo(eipNum);
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(info || { error: 'EIP not found' }));
    }
    // API: File content
    else if (pathname === '/api/file') {
        const repo = query.repo || '';
        const filepath = query.path || '';
        
        if (!REPOS[repo]) {
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: 'Invalid repo' }));
            return;
        }
        
        const fullPath = path.join(REPOS[repo], filepath);
        const content = getFileContent(fullPath);
        
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(content ? { path: filepath, content } : { error: 'File not found' }));
    }
    else {
        res.writeHead(404);
        res.end('Not Found');
    }
});

server.listen(PORT, 'localhost', () => {
    console.log(`
╔════════════════════════════════════════╗
║   ⟠  Ethereum Study Hub                ║
╚════════════════════════════════════════╝

🚀 Servidor rodando em: http://localhost:${PORT}

📚 Repositórios disponíveis:
   • go-ethereum (Geth) - Cliente principal
   • EIPs - Propostas de melhoria

⌨️  Pressione Ctrl+C para parar
    `);
});
