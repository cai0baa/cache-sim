#!/usr/bin/env python3
"""
Gerador de arquivos de teste realistas para simulador de cache.
Baseado na análise dos arquivos da Louise, especialmente o vortex.in.sem.persons.bin
"""

import struct
import random

def generate_realistic_workload(filename, num_addresses=50000):
    """
    Gera uma carga de trabalho realista com:
    - Localidade temporal (endereços repetidos)
    - Localidade espacial (endereços próximos)
    - Padrões de acesso mistos (sequencial + aleatório)
    """
    addresses = []
    
    # Base addresses para diferentes "regiões" de memória
    base_regions = [
        0x400000,    # Código do programa
        0x600000,    # Dados globais
        0x7FF000,    # Stack
        0x1000000,   # Heap
        0x2000000,   # Bibliotecas
    ]
    
    # 1. Gerar padrões sequenciais com localidade espacial (40%)
    for _ in range(int(num_addresses * 0.4)):
        base = random.choice(base_regions)
        sequence_len = random.randint(5, 20)
        start_offset = random.randint(0, 1000) * 4  # Alinhado em 4 bytes
        
        for i in range(sequence_len):
            addr = base + start_offset + (i * 4)
            addresses.append(addr)
    
    # 2. Gerar padrões com localidade temporal (30%)
    hot_addresses = []
    for _ in range(100):  # 100 endereços "quentes"
        base = random.choice(base_regions)
        offset = random.randint(0, 5000) * 4
        hot_addresses.append(base + offset)
    
    for _ in range(int(num_addresses * 0.3)):
        # Endereços quentes são acessados com mais frequência
        addr = random.choice(hot_addresses)
        addresses.append(addr)
    
    # 3. Gerar acessos aleatórios (20%)
    for _ in range(int(num_addresses * 0.2)):
        base = random.choice(base_regions)
        offset = random.randint(0, 10000) * 4
        addr = base + offset
        addresses.append(addr)
    
    # 4. Gerar padrões de loop (10%)
    loop_patterns = []
    for _ in range(20):  # 20 padrões de loop diferentes
        pattern = []
        base = random.choice(base_regions)
        for i in range(random.randint(3, 8)):
            offset = random.randint(0, 200) * 4
            pattern.append(base + offset)
        loop_patterns.append(pattern)
    
    for _ in range(int(num_addresses * 0.1)):
        pattern = random.choice(loop_patterns)
        addr = random.choice(pattern)
        addresses.append(addr)
    
    # Embaralhar para misturar os padrões
    random.shuffle(addresses)
    
    # Escrever arquivo binário
    with open(filename, 'wb') as f:
        for addr in addresses[:num_addresses]:  # Garantir número exato
            f.write(struct.pack('I', addr))
    
    print(f"Gerado {filename}: {len(addresses[:num_addresses])} endereços realistas")
    return addresses[:num_addresses]

def analyze_addresses(addresses):
    """Analisa padrões nos endereços gerados"""
    unique_blocks = set()
    repeated_blocks = 0
    
    for addr in addresses:
        block_addr = addr >> 2  # Assumindo blocos de 4 bytes
        if block_addr in unique_blocks:
            repeated_blocks += 1
        unique_blocks.add(block_addr)
    
    print(f"  Blocos únicos: {len(unique_blocks)}")
    print(f"  Acessos repetidos: {repeated_blocks}")
    print(f"  Taxa de repetição: {repeated_blocks/len(addresses)*100:.1f}%")

def main():
    print("Gerando arquivos de teste realistas...")
    
    # Gerar diferentes tamanhos
    sizes = [
        (1000, "realistic_1k.bin"),
        (10000, "realistic_10k.bin"),
        (50000, "realistic_50k.bin"),
    ]
    
    for size, filename in sizes:
        addresses = generate_realistic_workload(filename, size)
        analyze_addresses(addresses)
        print()
    
    print("Arquivos realistas gerados com sucesso!")
    print("\nComparando com dados da Louise:")
    print("- Localidade temporal: ✅ Endereços repetidos")  
    print("- Localidade espacial: ✅ Endereços próximos")
    print("- Padrões mistos: ✅ Sequencial + aleatório + loops")
    print("- Regiões de memória: ✅ Código, dados, stack, heap")

if __name__ == "__main__":
    main()