#!/usr/bin/env python3
"""
Simulador de Cache Multi-Nível
Arquitetura e Organização de Computadores II - 2025/1
Prof. Júlio Carlos Balzano de Mattos

Implementação de um simulador parametrizável para até 3 níveis de cache (L1, L2, L3)
com política de substituição randômica e relatório detalhado de estatísticas.
"""

import sys
import math
import random
import struct


class CacheLine:
    """Representa uma linha (bloco) da cache"""
    
    def __init__(self):
        self.valid = False  # Bit de validade
        self.tag = -1       # Tag do endereço


class CacheSet:
    """Representa um conjunto de linhas da cache"""
    
    def __init__(self, associativity):
        self.lines = [CacheLine() for _ in range(associativity)]
        self.associativity = associativity
    
    def find_line_by_tag(self, tag):
        """Busca uma linha pelo tag. Retorna (linha, índice) ou (None, -1)"""
        for i, line in enumerate(self.lines):
            if line.valid and line.tag == tag:
                return line, i
        return None, -1
    
    def find_empty_line(self):
        """Busca uma linha vazia. Retorna (linha, índice) ou (None, -1)"""
        for i, line in enumerate(self.lines):
            if not line.valid:
                return line, i
        return None, -1
    
    def get_random_line(self):
        """Retorna uma linha aleatória para substituição"""
        index = random.randint(0, self.associativity - 1)
        return self.lines[index], index


class CacheLevel:
    """Representa um nível de cache (L1, L2 ou L3)"""
    
    def __init__(self, nsets, bsize, assoc):
        self.nsets = nsets      # Número de conjuntos
        self.bsize = bsize      # Tamanho do bloco em bytes
        self.assoc = assoc      # Associatividade
        
        # Cálculo dos bits para decomposição do endereço
        self.offset_bits = int(math.log2(bsize))
        self.index_bits = int(math.log2(nsets))
        self.tag_bits = 32 - self.offset_bits - self.index_bits
        
        # Estrutura da cache: dicionário de conjuntos
        self.sets = {}
        for i in range(nsets):
            self.sets[i] = CacheSet(assoc)
        
        # Contadores de estatísticas
        self.total_accesses = 0
        self.hits = 0
        self.misses = 0
        self.compulsory_misses = 0
        self.capacity_conflict_misses = 0
    
    def _decompose_address(self, address):
        """Decompõe o endereço de 32 bits em tag, índice e offset"""
        # Extrai o índice (bits do meio)
        index = (address >> self.offset_bits) & ((1 << self.index_bits) - 1)
        
        # Extrai o tag (bits mais significativos)
        tag = address >> (self.offset_bits + self.index_bits)
        
        return tag, index
    
    def access(self, address, is_compulsory=False):
        """
        Acessa a cache com o endereço dado.
        Retorna True para hit, False para miss.
        """
        self.total_accesses += 1
        tag, index = self._decompose_address(address)
        
        # Acessa o conjunto correspondente
        cache_set = self.sets[index]
        
        # Verifica se é um hit
        line, _ = cache_set.find_line_by_tag(tag)
        if line is not None:
            # HIT: tag encontrado no conjunto
            self.hits += 1
            return True
        
        # MISS: tag não encontrado
        self.misses += 1
        
        # Classifica o tipo de miss
        if is_compulsory:
            self.compulsory_misses += 1
        else:
            self.capacity_conflict_misses += 1
        
        # Política de substituição: busca linha vazia primeiro
        line, _ = cache_set.find_empty_line()
        if line is None:
            # Todas as linhas ocupadas, substitui aleatoriamente
            line, _ = cache_set.get_random_line()
        
        # Atualiza a linha selecionada
        line.valid = True
        line.tag = tag
        
        return False
    
    def get_hit_ratio(self):
        """Calcula e retorna a taxa de acertos"""
        if self.total_accesses == 0:
            return 0.0
        return self.hits / self.total_accesses
    
    def get_miss_ratio(self):
        """Calcula e retorna a taxa de falhas"""
        if self.total_accesses == 0:
            return 0.0
        return self.misses / self.total_accesses


class CacheSimulator:
    """Simulador principal que coordena múltiplos níveis de cache"""
    
    def __init__(self, configs):
        """
        Inicializa o simulador com as configurações dos níveis de cache.
        configs: lista de dicionários com 'nsets', 'bsize' e 'assoc'
        """
        self.levels = []
        for config in configs:
            level = CacheLevel(config['nsets'], config['bsize'], config['assoc'])
            self.levels.append(level)
        
        # Conjunto global para rastrear blocos já vistos (para misses compulsórios)
        self.seen_blocks = set()
        
        # Contadores globais
        self.total_memory_accesses = 0
    
    def _get_block_address(self, address, block_size):
        """Calcula o endereço do bloco (endereço sem offset)"""
        return address >> int(math.log2(block_size))
    
    def access_hierarchy(self, address):
        """Acessa a hierarquia de cache, começando pela L1"""
        self.total_memory_accesses += 1
        
        # Verifica se é um miss compulsório (primeiro acesso ao bloco)
        # Usa o tamanho de bloco da L1 para determinar o endereço do bloco
        block_address = self._get_block_address(address, self.levels[0].bsize)
        is_compulsory = block_address not in self.seen_blocks
        
        if is_compulsory:
            self.seen_blocks.add(block_address)
        
        # Acessa L1
        if self.levels[0].access(address, is_compulsory):
            # Hit na L1, não precisa acessar outros níveis
            return
        
        # Miss na L1, verifica se há L2
        if len(self.levels) > 1:
            if self.levels[1].access(address, is_compulsory):
                # Hit na L2, não precisa acessar L3
                return
            
            # Miss na L2, verifica se há L3
            if len(self.levels) > 2:
                self.levels[2].access(address, is_compulsory)
    
    def run_simulation(self, input_file):
        """Executa a simulação lendo endereços do arquivo de entrada"""
        addresses = self._read_addresses(input_file)
        
        print(f"Iniciando simulação com {len(addresses)} endereços...")
        
        for address in addresses:
            self.access_hierarchy(address)
        
        print("Simulação concluída!")
    
    def _read_addresses(self, filename):
        """Lê endereços de 32 bits de um arquivo binário"""
        addresses = []
        try:
            with open(filename, 'rb') as f:
                while True:
                    chunk = f.read(4)  # Lê 4 bytes (32 bits)
                    if not chunk:
                        break
                    # Desempacota como inteiro unsigned de 32 bits
                    addr = struct.unpack('I', chunk)[0]
                    addresses.append(addr)
        except FileNotFoundError:
            print(f"Erro: Arquivo de entrada '{filename}' não encontrado.")
            print("Verifique se o caminho do arquivo está correto.")
            sys.exit(1)
        except Exception as e:
            print(f"Erro ao ler arquivo binário: {e}")
            print("Verifique se o arquivo contém endereços de 32 bits em formato binário.")
            sys.exit(1)
        
        return addresses
    
    def print_report(self):
        """Imprime o relatório de estatísticas"""
        print("\n" + "="*60)
        print("RELATÓRIO DE SIMULAÇÃO DE CACHE")
        print("="*60)
        
        for i, level in enumerate(self.levels):
            level_name = f"L{i+1}"
            print(f"\n{level_name} Cache:")
            print(f"  Configuração: {level.nsets} conjuntos, {level.bsize} bytes/bloco, associatividade {level.assoc}")
            print(f"  Total de acessos: {level.total_accesses}")
            print(f"  Hits: {level.hits}")
            print(f"  Misses: {level.misses}")
            print(f"  Miss compulsórios: {level.compulsory_misses}")
            print(f"  Miss capacidade+conflito: {level.capacity_conflict_misses}")
            print(f"  Hit ratio: {level.get_hit_ratio():.4f} ({level.get_hit_ratio()*100:.2f}%)")
            print(f"  Miss ratio: {level.get_miss_ratio():.4f} ({level.get_miss_ratio()*100:.2f}%)")
        
        print(f"\nTotal de acessos à memória: {self.total_memory_accesses}")
        print("="*60)


def parse_arguments():
    """Parse dos argumentos da linha de comando"""
    if len(sys.argv) < 2:
        print("Uso: cache_simulator <nsets>:<bsize>:<assoc> [<nsets>:<bsize>:<assoc> ...] <arquivo_entrada>")
        print("")
        print("Parâmetros:")
        print("  <nsets>  - número de conjuntos na cache (deve ser potência de 2)")
        print("  <bsize>  - tamanho do bloco em bytes (deve ser potência de 2)")
        print("  <assoc>  - associatividade")
        print("")
        print("Exemplos:")
        print("  cache_simulator default entrada.bin")
        print("  cache_simulator 1024:4:1 entrada.bin")
        print("  cache_simulator 1024:4:1 256:8:2 entrada.bin")
        print("  cache_simulator 1024:4:1 256:8:2 128:16:4 entrada.bin")
        print("")
        print("Configuração padrão: cache com mapeamento direto, 1024 conjuntos, blocos de 4 bytes")
        print("  Use 'default' como primeiro parâmetro para usar a configuração padrão")
        sys.exit(1)
    
    configs = []
    args = sys.argv[1:]
    input_file = args[-1]
    cache_params = args[:-1]
    
    # Suporte à configuração padrão
    if len(args) == 2 and args[0].lower() == 'default':
        configs.append({
            'nsets': 1024,
            'bsize': 4,
            'assoc': 1
        })
        return configs, input_file
    
    for param_str in cache_params:
        try:
            parts = param_str.split(':')
            if len(parts) != 3:
                raise ValueError("Formato inválido")
            
            nsets = int(parts[0])
            bsize = int(parts[1])
            assoc = int(parts[2])
            
            # Validações básicas
            if nsets <= 0 or bsize <= 0 or assoc <= 0:
                raise ValueError("todos os valores devem ser positivos")
            
            if not (nsets & (nsets - 1)) == 0:
                raise ValueError(f"número de conjuntos ({nsets}) deve ser potência de 2")
            
            if not (bsize & (bsize - 1)) == 0:
                raise ValueError(f"tamanho do bloco ({bsize}) deve ser potência de 2")
            
            configs.append({
                'nsets': nsets,
                'bsize': bsize,
                'assoc': assoc
            })
            
        except (ValueError, IndexError) as e:
            print(f"Erro no parâmetro '{param_str}': {e}")
            print("Formato esperado: <nsets>:<bsize>:<assoc>")
            print("Exemplo: 1024:4:1 (1024 conjuntos, 4 bytes/bloco, mapeamento direto)")
            sys.exit(1)
    
    if len(configs) > 3:
        print("Erro: Máximo de 3 níveis de cache permitidos (L1, L2, L3)")
        sys.exit(1)
    
    return configs, input_file


def main():
    """Função principal"""
    print("Simulador de Cache Multi-Nível")
    print("AOC II - 2025/1")
    
    # Parse dos argumentos
    configs, input_file = parse_arguments()
    
    print(f"\nConfigurações de cache:")
    for i, config in enumerate(configs):
        print(f"  L{i+1}: {config['nsets']} conjuntos, {config['bsize']} bytes/bloco, associatividade {config['assoc']}")
    print(f"Arquivo de entrada: {input_file}")
    
    # Inicializa e executa o simulador
    simulator = CacheSimulator(configs)
    simulator.run_simulation(input_file)
    simulator.print_report()


if __name__ == "__main__":
    main()