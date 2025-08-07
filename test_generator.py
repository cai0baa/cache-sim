#!/usr/bin/env python3
"""
Gerador de arquivos de teste para o simulador de cache.
Cria arquivos binários com sequências de endereços para testar o simulador.
"""

import struct
import random

def generate_sequential_addresses(filename, start_addr, count, step=4):
    """Gera endereços sequenciais"""
    with open(filename, 'wb') as f:
        for i in range(count):
            addr = start_addr + (i * step)
            f.write(struct.pack('I', addr))
    print(f"Gerado {filename}: {count} endereços sequenciais começando em {start_addr:#x}")

def generate_random_addresses(filename, count, max_addr=0xFFFFFFFF):
    """Gera endereços aleatórios"""
    with open(filename, 'wb') as f:
        for _ in range(count):
            addr = random.randint(0, max_addr)
            f.write(struct.pack('I', addr))
    print(f"Gerado {filename}: {count} endereços aleatórios")

def generate_pattern_addresses(filename, base_addrs, repetitions=10):
    """Gera padrão de endereços repetidos para testar hits"""
    with open(filename, 'wb') as f:
        for _ in range(repetitions):
            for addr in base_addrs:
                f.write(struct.pack('I', addr))
    print(f"Gerado {filename}: padrão de {len(base_addrs)} endereços repetido {repetitions} vezes")

def main():
    print("Gerando arquivos de teste...")
    
    # Teste 1: Endereços sequenciais (bom para testar cache sequencial)
    generate_sequential_addresses('test_sequential.bin', 0x1000, 1000, 4)
    
    # Teste 2: Endereços aleatórios (teste geral)
    generate_random_addresses('test_random.bin', 1000)
    
    # Teste 3: Padrão repetitivo (deve gerar muitos hits após os primeiros misses)
    pattern = [0x1000, 0x2000, 0x3000, 0x4000, 0x5000]
    generate_pattern_addresses('test_pattern.bin', pattern, 20)
    
    # Teste 4: Endereços que causam conflitos (mesmo índice, tags diferentes)
    # Para cache com 1024 conjuntos e blocos de 4 bytes:
    # Endereços que mapeiam para o mesmo conjunto (índice 0)
    conflict_addrs = []
    for i in range(10):
        # Endereços com diferentes tags mas mesmo índice
        addr = (i << 14) | 0x0000  # Tag diferente, índice 0, offset 0
        conflict_addrs.append(addr)
    
    with open('test_conflict.bin', 'wb') as f:
        for _ in range(5):  # Repete 5 vezes para ver conflitos
            for addr in conflict_addrs:
                f.write(struct.pack('I', addr))
    print(f"Gerado test_conflict.bin: {len(conflict_addrs)} endereços conflitantes repetidos 5 vezes")
    
    print("\nArquivos de teste gerados:")
    print("- test_sequential.bin: endereços sequenciais")
    print("- test_random.bin: endereços aleatórios") 
    print("- test_pattern.bin: padrão repetitivo")
    print("- test_conflict.bin: endereços conflitantes")

if __name__ == "__main__":
    main()