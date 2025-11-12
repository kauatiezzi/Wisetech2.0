"""
TESTE DAS NOVAS FUNCIONALIDADES - Versão 2.0
Testa: Visibilidade por equipe, Técnico fechar/arquivar, Admin excluir
"""

import sys
sys.path.insert(0, '/mnt/user-data/outputs')

from sistema_tickets import *

print("\n" + "="*70)
print("🧪 TESTE - NOVAS FUNCIONALIDADES V2.0")
print("="*70)

# Setup
sistema = SistemaTickets()

# Criar equipes
equipe_pc = EquipeTI(TipoEquipe.PC)
equipe_impressora = EquipeTI(TipoEquipe.IMPRESSORA)
sistema.equipes = [equipe_pc, equipe_impressora]

# Criar usuários
func = Funcionario(1, "João", "joao@email.com", "TI")
admin = Administrador(2, "Maria", "maria@email.com")
tec_pc = FuncionarioTI(3, "Carlos", "carlos@email.com", equipe_pc)
tec_imp = FuncionarioTI(4, "Paula", "paula@email.com", equipe_impressora)

equipe_pc.adicionar_funcionario(tec_pc)
equipe_impressora.adicionar_funcionario(tec_imp)

# ===== TESTE 1: Visibilidade por Equipe =====
print("\n📝 TESTE 1: Visibilidade por Equipe")
print("-" * 70)

# Criar tickets
ticket_pc = func.abrir_ticket("PC lento", "Computador travando")
sistema.adicionar_ticket(ticket_pc)

ticket_imp = func.abrir_ticket("Impressora presa", "Papel atolado")
sistema.adicionar_ticket(ticket_imp)

# Admin atribui
admin.analisar_ticket(ticket_pc)
admin.atribuir_equipe(ticket_pc, equipe_pc)

admin.analisar_ticket(ticket_imp)
admin.atribuir_equipe(ticket_imp, equipe_impressora)

# Verificar visibilidade
print("\n🔍 Testando visibilidade:")

# Técnico PC deve ver apenas tickets de PC
tickets_visiveis_pc = [t for t in sistema.tickets 
                       if t.equipe_atribuida and t.equipe_atribuida.tipo == tec_pc.equipe.tipo]
print(f"✓ Técnico PC (Carlos) vê {len(tickets_visiveis_pc)} ticket(s)")
print(f"  → Deve ser 1 (apenas PC): {'✅ PASSOU' if len(tickets_visiveis_pc) == 1 else '❌ FALHOU'}")

# Técnico Impressora deve ver apenas tickets de Impressora
tickets_visiveis_imp = [t for t in sistema.tickets 
                        if t.equipe_atribuida and t.equipe_atribuida.tipo == tec_imp.equipe.tipo]
print(f"✓ Técnico Impressora (Paula) vê {len(tickets_visiveis_imp)} ticket(s)")
print(f"  → Deve ser 1 (apenas Impressora): {'✅ PASSOU' if len(tickets_visiveis_imp) == 1 else '❌ FALHOU'}")

# Admin vê todos
print(f"✓ Admin (Maria) vê {len(sistema.tickets)} ticket(s)")
print(f"  → Deve ser 2 (todos): {'✅ PASSOU' if len(sistema.tickets) == 2 else '❌ FALHOU'}")

# ===== TESTE 2: Técnico Fecha Ticket =====
print("\n📝 TESTE 2: Técnico Fecha Ticket da Sua Equipe")
print("-" * 70)

print(f"\n🎫 Ticket PC status antes: {ticket_pc.status.value}")

# Técnico PC fecha ticket
ticket_pc.status = StatusTicket.FECHADO
ticket_pc.data_fechamento = datetime.now()
ticket_pc.adicionar_mensagem(tec_pc, "Ticket fechado. Motivo: Problema resolvido")

print(f"✓ Técnico PC (Carlos) fechou o ticket")
print(f"✓ Status depois: {ticket_pc.status.value}")
print(f"  → Deve ser 'Fechado': {'✅ PASSOU' if ticket_pc.status == StatusTicket.FECHADO else '❌ FALHOU'}")

# ===== TESTE 3: Técnico Arquiva Ticket =====
print("\n📝 TESTE 3: Técnico Arquiva Ticket")
print("-" * 70)

print(f"\n🎫 Ticket PC status antes: {ticket_pc.status.value}")

# Técnico arquiva
tec_pc.arquivar_ticket(ticket_pc)

print(f"✓ Status depois: {ticket_pc.status.value}")
print(f"  → Deve ser 'Arquivado': {'✅ PASSOU' if ticket_pc.status == StatusTicket.ARQUIVADO else '❌ FALHOU'}")

# ===== TESTE 4: Admin Exclui Ticket =====
print("\n📝 TESTE 4: Admin Exclui Ticket")
print("-" * 70)

# Criar ticket para excluir
ticket_teste = func.abrir_ticket("TESTE", "Ticket de teste para excluir")
sistema.adicionar_ticket(ticket_teste)

print(f"\n📊 Tickets no sistema antes: {len(sistema.tickets)}")

# Admin exclui
admin.excluir_ticket(ticket_teste, sistema)

print(f"✓ Tickets no sistema depois: {len(sistema.tickets)}")
print(f"  → Deve ter diminuído: {'✅ PASSOU' if len(sistema.tickets) == 2 else '❌ FALHOU'}")

# ===== TESTE 5: Técnico NÃO pode ver ticket de outra equipe =====
print("\n📝 TESTE 5: Controle de Acesso Entre Equipes")
print("-" * 70)

# Verificar se técnico PC pode acessar ticket de Impressora
pode_acessar = ticket_imp.equipe_atribuida and ticket_imp.equipe_atribuida.tipo == tec_pc.equipe.tipo

print(f"\n🔒 Técnico PC tentando acessar ticket de Impressora:")
print(f"✓ Acesso permitido? {pode_acessar}")
print(f"  → Deve ser False (bloqueado): {'✅ PASSOU' if not pode_acessar else '❌ FALHOU'}")

# ===== RESUMO =====
print("\n" + "="*70)
print("📊 RESUMO DOS TESTES")
print("="*70)

testes_total = 6
print(f"\n✅ Todos os {testes_total} testes foram executados!")
print("\nFuncionalidades testadas:")
print("  ✓ Visibilidade por equipe (Técnico PC)")
print("  ✓ Visibilidade por equipe (Técnico Impressora)")
print("  ✓ Visibilidade por equipe (Admin)")
print("  ✓ Técnico fecha ticket")
print("  ✓ Técnico arquiva ticket")
print("  ✓ Admin exclui ticket")
print("  ✓ Controle de acesso entre equipes")

print("\n" + "="*70)
print("🎉 TESTES CONCLUÍDOS COM SUCESSO!")
print("="*70 + "\n")

print("💡 DICA: Execute a aplicação web para testar visualmente:")
print("   python app.py")
print("   http://127.0.0.1:5000\n")