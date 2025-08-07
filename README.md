# Simulador de Cache Multi-Nível

**Trabalho de Arquitetura e Organização de Computadores II - 2025/1**  
Prof. Júlio Carlos Balzano de Mattos

Implementação de um simulador parametrizável de cache unified para até 3 níveis (L1, L2, L3) com política de substituição randômica e relatório detalhado de estatísticas.

---

## 📋 Como Usar o Simulador

### 1. **Uso Básico**

```bash
python cache_simulator.py <configuração_cache> <arquivo_entrada>
```

### 2. **Formato da Configuração**

Cada configuração segue o formato: `<nsets>:<bsize>:<assoc>`

- **`nsets`** - Número de conjuntos (deve ser potência de 2)
- **`bsize`** - Tamanho do bloco em bytes (deve ser potência de 2)  
- **`assoc`** - Associatividade

### 3. **Exemplos Práticos**

#### **Configuração Padrão (Recomendado)**
```bash
python cache_simulator.py default realistic_10k.bin
```

#### **Cache L1 Apenas**
```bash
python cache_simulator.py 1024:4:1 realistic_10k.bin
```

#### **Hierarquia L1 + L2**
```bash
python cache_simulator.py 1024:4:1 256:8:2 realistic_10k.bin
```

#### **Hierarquia L1 + L2 + L3**
```bash
python cache_simulator.py 512:4:1 128:8:2 64:16:4 realistic_10k.bin
```

---

## 📊 Exemplo de Saída

```
Simulador de Cache Multi-Nível
AOC II - 2025/1

Configurações de cache:
  L1: 1024 conjuntos, 4 bytes/bloco, associatividade 1
Arquivo de entrada: realistic_10k.bin
Iniciando simulação com 10000 endereços...
Simulação concluída!

============================================================
RELATÓRIO DE SIMULAÇÃO DE CACHE
============================================================

L1 Cache:
  Configuração: 1024 conjuntos, 4 bytes/bloco, associatividade 1
  Total de acessos: 10000
  Hits: 1772
  Misses: 8228
  Miss compulsórios: 4592
  Miss capacidade+conflito: 3636
  Hit ratio: 0.1772 (17.72%)
  Miss ratio: 0.8228 (82.28%)

Total de acessos à memória: 10000
============================================================
```

---

## 📖 Interpretando os Resultados

### **Estatísticas por Nível**

- **Total de acessos**: Número de endereços processados neste nível
- **Hits**: Acessos que encontraram o dado na cache (sucesso)
- **Misses**: Acessos que não encontraram o dado (falha)

### **Tipos de Misses**

- **Miss compulsórios**: Primeiro acesso a um bloco de memória (inevitáveis)
- **Miss capacidade+conflito**: Falhas por limitações da cache ou conflitos

### **Taxas de Performance**

- **Hit ratio**: Percentual de sucesso da cache (quanto maior, melhor)
- **Miss ratio**: Percentual de falhas da cache (quanto menor, melhor)

### **Como Analisar**

✅ **Hit ratios típicos**:
- Cache L1: 85-95% (excelente), 70-85% (bom), <70% (ruim)
- Cache L2: 50-80% (bom para misses da L1)
- Cache L3: 30-60% (razoável para misses da L2)

✅ **Interpretação prática**:
- **17.72% hits**: Cache está capturando alguma localidade
- **4592 compulsórios**: Blocos únicos sendo acessados
- **3636 conflitos**: Cache poderia se beneficiar de maior associatividade

---

## 🔧 Gerando Arquivos de Teste

### **Dados Realistas (Recomendado)**

```bash
python generate_realistic.py
```

Cria arquivos com padrões de acesso realistas:
- `realistic_1k.bin` - 1.000 endereços (teste rápido)
- `realistic_10k.bin` - 10.000 endereços (teste padrão)
- `realistic_50k.bin` - 50.000 endereços (teste extensivo)

### **Dados Sintéticos**

```bash
python test_generator.py
```

Cria arquivos para testes específicos:
- `test_sequential.bin` - Endereços sequenciais
- `test_random.bin` - Endereços aleatórios
- `test_pattern.bin` - Padrões repetitivos
- `test_conflict.bin` - Conflitos intencionais

### **Qual Usar?**

- **Para avaliação geral**: Use `realistic_10k.bin`
- **Para teste rápido**: Use `realistic_1k.bin`
- **Para casos específicos**: Use `test_*.bin`

---

## ⚙️ Configurações Comuns

### **Testes Básicos**

```bash
# Configuração padrão do trabalho
python cache_simulator.py default realistic_10k.bin

# Cache direct-mapped pequena
python cache_simulator.py 256:4:1 realistic_10k.bin

# Cache totalmente associativa pequena  
python cache_simulator.py 64:4:16 realistic_10k.bin
```

### **Comparando Associatividades**

```bash
# Direct-mapped (associatividade 1)
python cache_simulator.py 1024:4:1 realistic_10k.bin

# 2-way associative
python cache_simulator.py 1024:4:2 realistic_10k.bin

# 4-way associative
python cache_simulator.py 1024:4:4 realistic_10k.bin
```

### **Testando Hierarquias**

```bash
# L1 + L2 balanceadas
python cache_simulator.py 512:4:2 128:8:4 realistic_10k.bin

# L1 pequena + L2 grande
python cache_simulator.py 256:4:1 1024:8:2 realistic_10k.bin

# Hierarquia completa
python cache_simulator.py 512:4:1 128:8:2 32:16:4 realistic_10k.bin
```

---

## 🔧 Troubleshooting

### **Erros Comuns**

#### **"Número de conjuntos deve ser potência de 2"**
```bash
# ❌ Errado
python cache_simulator.py 1000:4:1 arquivo.bin

# ✅ Correto  
python cache_simulator.py 1024:4:1 arquivo.bin
```

#### **"Tamanho do bloco deve ser potência de 2"**
```bash
# ❌ Errado
python cache_simulator.py 1024:3:1 arquivo.bin

# ✅ Correto
python cache_simulator.py 1024:4:1 arquivo.bin
```

#### **"Arquivo não encontrado"**
```bash
# Gere primeiro os arquivos de teste
python generate_realistic.py
python cache_simulator.py default realistic_10k.bin
```

### **Dicas de Performance**

- **Arquivos grandes**: Use timeout para testes longos
- **Múltiplos testes**: Crie script para automatizar
- **Comparações**: Mantenha mesmo arquivo de entrada

---

## 📁 Estrutura do Projeto

```
CacheSim/
├── cache_simulator.py          # 🎯 Simulador principal
├── test_generator.py           # 🔧 Gerador de testes básicos  
├── generate_realistic.py       # 🎲 Gerador de dados realistas
├── realistic_10k.bin          # 📊 Exemplo de arquivo realista
├── README.md                  # 📚 Este manual
└── AOCII_Trabalho_...pdf      # 📋 Especificação do trabalho
```

---

## ✅ Requisitos Atendidos

- ✅ **Simulação de até 3 níveis** (L1, L2, L3)
- ✅ **Cache unificada** (dados + instruções)
- ✅ **Endereços de 32 bits** com endereçamento a bytes
- ✅ **Configuração por linha de comando**
- ✅ **Política de substituição randômica**
- ✅ **Relatório completo de estatísticas**
- ✅ **Classificação de misses** (compulsórios vs capacidade+conflito)
- ✅ **Arquivo de entrada binário**

---

## 🎯 Começando Rapidamente

1. **Teste básico**:
   ```bash
   python cache_simulator.py default realistic_10k.bin
   ```

2. **Gerar mais arquivos**:
   ```bash
   python generate_realistic.py
   ```

3. **Experimentar configurações**:
   ```bash
   python cache_simulator.py 512:8:2 realistic_10k.bin
   ```

**Pronto para usar! 🚀**