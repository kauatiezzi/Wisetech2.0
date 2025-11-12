from enum import Enum
from datetime import datetime
from typing import List, Optional


# ===== ENUMS =====
class StatusTicket(Enum):
    ABERTO = "Aberto"
    EM_ANALISE = "Em Análise"
    ATRIBUIDO = "Atribuído"
    FECHADO = "Fechado"
    ARQUIVADO = "Arquivado"


class TipoEquipe(Enum):
    PC = "PC"
    IMPRESSORA = "Impressora"
    REDE = "Rede"
    SOFTWARE = "Software"


# ===== CLASSES BASE =====
class Usuario:
    """Classe base para todos os usuários do sistema"""
    def __init__(self, id: int, nome: str, email: str):
        self.id = id
        self.nome = nome
        self.email = email
    
    def __str__(self):
        return f"{self.__class__.__name__}: {self.nome}"


class Mensagem:
    """Representa uma mensagem no chat do ticket"""
    def __init__(self, autor: Usuario, conteudo: str):
        self.autor = autor
        self.conteudo = conteudo
        self.data_hora = datetime.now()
    
    def __str__(self):
        return f"[{self.data_hora.strftime('%d/%m/%Y %H:%M')}] {self.autor.nome}: {self.conteudo}"


# ===== USUÁRIOS =====
class Funcionario(Usuario):
    """Funcionário da empresa que abre tickets"""
    def __init__(self, id: int, nome: str, email: str, departamento: str):
        super().__init__(id, nome, email)
        self.departamento = departamento
    
    def abrir_ticket(self, titulo: str, descricao: str) -> 'Ticket':
        """Abre um novo ticket"""
        ticket = Ticket(titulo, descricao, self)
        print(f"✓ Ticket #{ticket.id} aberto por {self.nome}")
        return ticket
    
    def enviar_mensagem(self, ticket: 'Ticket', mensagem: str):
        """Envia mensagem no chat do ticket"""
        ticket.adicionar_mensagem(self, mensagem)


class Administrador(Usuario):
    """Administrador que gerencia os tickets"""
    def __init__(self, id: int, nome: str, email: str):
        super().__init__(id, nome, email)
    
    def analisar_ticket(self, ticket: 'Ticket'):
        """Coloca ticket em análise"""
        if ticket.status == StatusTicket.ABERTO:
            ticket.status = StatusTicket.EM_ANALISE
            print(f"✓ Ticket #{ticket.id} em análise por {self.nome}")
        else:
            print(f"✗ Ticket #{ticket.id} não está aberto")
    
    def atribuir_equipe(self, ticket: 'Ticket', equipe_ti: 'EquipeTI'):
        """Atribui ticket para uma equipe de TI"""
        if ticket.status in [StatusTicket.ABERTO, StatusTicket.EM_ANALISE]:
            ticket.equipe_atribuida = equipe_ti
            ticket.status = StatusTicket.ATRIBUIDO
            print(f"✓ Ticket #{ticket.id} atribuído para equipe {equipe_ti.tipo.value}")
        else:
            print(f"✗ Não é possível atribuir o ticket #{ticket.id}")
    
    def fechar_ticket(self, ticket: 'Ticket', motivo: str = ""):
        """Fecha o ticket"""
        ticket.status = StatusTicket.FECHADO
        ticket.data_fechamento = datetime.now()
        print(f"✓ Ticket #{ticket.id} fechado por {self.nome}")
        if motivo:
            ticket.adicionar_mensagem(self, f"Ticket fechado. Motivo: {motivo}")
    
    def excluir_ticket(self, ticket: 'Ticket', sistema: 'SistemaTickets'):
        """Exclui o ticket do sistema"""
        if sistema.excluir_ticket(ticket.id):
            print(f"✓ Ticket #{ticket.id} excluído por {self.nome}")
        else:
            print(f"✗ Ticket #{ticket.id} não encontrado")
    
    def enviar_mensagem(self, ticket: 'Ticket', mensagem: str):
        """Envia mensagem no chat do ticket"""
        ticket.adicionar_mensagem(self, mensagem)


class FuncionarioTI(Usuario):
    """Funcionário de TI que resolve os tickets"""
    def __init__(self, id: int, nome: str, email: str, equipe: 'EquipeTI'):
        super().__init__(id, nome, email)
        self.equipe = equipe
    
    def arquivar_ticket(self, ticket: 'Ticket'):
        """Arquiva o ticket após resolução"""
        if ticket.status == StatusTicket.FECHADO:
            ticket.status = StatusTicket.ARQUIVADO
            print(f"✓ Ticket #{ticket.id} arquivado por {self.nome}")
        else:
            print(f"✗ Ticket #{ticket.id} precisa estar fechado para ser arquivado")
    
    def enviar_mensagem(self, ticket: 'Ticket', mensagem: str):
        """Envia mensagem no chat do ticket"""
        ticket.adicionar_mensagem(self, mensagem)


# ===== EQUIPE E TICKET =====
class EquipeTI:
    """Representa uma equipe de TI especializada"""
    def __init__(self, tipo: TipoEquipe):
        self.tipo = tipo
        self.funcionarios: List[FuncionarioTI] = []
    
    def adicionar_funcionario(self, funcionario: FuncionarioTI):
        """Adiciona um funcionário na equipe"""
        self.funcionarios.append(funcionario)
    
    def __str__(self):
        return f"Equipe {self.tipo.value} ({len(self.funcionarios)} funcionários)"


class Ticket:
    """Representa um ticket no sistema"""
    _contador_id = 1
    
    def __init__(self, titulo: str, descricao: str, solicitante: Funcionario):
        self.id = Ticket._contador_id
        Ticket._contador_id += 1
        self.titulo = titulo
        self.descricao = descricao
        self.solicitante = solicitante
        self.status = StatusTicket.ABERTO
        self.equipe_atribuida: Optional[EquipeTI] = None
        self.mensagens: List[Mensagem] = []
        self.data_abertura = datetime.now()
        self.data_fechamento: Optional[datetime] = None
    
    def adicionar_mensagem(self, autor: Usuario, conteudo: str):
        """Adiciona uma mensagem ao chat do ticket"""
        mensagem = Mensagem(autor, conteudo)
        self.mensagens.append(mensagem)
        print(f"✓ Mensagem adicionada ao ticket #{self.id}")
    
    def exibir_detalhes(self):
        """Exibe informações completas do ticket"""
        print("\n" + "="*60)
        print(f"TICKET #{self.id}")
        print("="*60)
        print(f"Título: {self.titulo}")
        print(f"Descrição: {self.descricao}")
        print(f"Solicitante: {self.solicitante.nome} ({self.solicitante.departamento})")
        print(f"Status: {self.status.value}")
        if self.equipe_atribuida:
            print(f"Equipe: {self.equipe_atribuida.tipo.value}")
        print(f"Data Abertura: {self.data_abertura.strftime('%d/%m/%Y %H:%M')}")
        if self.data_fechamento:
            print(f"Data Fechamento: {self.data_fechamento.strftime('%d/%m/%Y %H:%M')}")
        
        if self.mensagens:
            print("\n--- CHAT ---")
            for msg in self.mensagens:
                print(msg)
        print("="*60 + "\n")


# ===== SISTEMA =====
class SistemaTickets:
    """Sistema central de gerenciamento de tickets"""
    def __init__(self):
        self.tickets: List[Ticket] = []
        self.usuarios: List[Usuario] = []
        self.equipes: List[EquipeTI] = []
    
    def adicionar_ticket(self, ticket: Ticket):
        """Adiciona ticket ao sistema"""
        self.tickets.append(ticket)
    
    def excluir_ticket(self, ticket_id: int) -> bool:
        """Remove ticket do sistema"""
        for i, ticket in enumerate(self.tickets):
            if ticket.id == ticket_id:
                self.tickets.pop(i)
                return True
        return False
    
    def buscar_ticket(self, ticket_id: int) -> Optional[Ticket]:
        """Busca ticket por ID"""
        for ticket in self.tickets:
            if ticket.id == ticket_id:
                return ticket
        return None
    
    def listar_tickets(self, status: Optional[StatusTicket] = None):
        """Lista todos os tickets ou filtra por status"""
        tickets_filtrados = self.tickets
        if status:
            tickets_filtrados = [t for t in self.tickets if t.status == status]
        
        print(f"\n{'ID':<6} {'Título':<30} {'Status':<15} {'Solicitante':<20}")
        print("-" * 71)
        for ticket in tickets_filtrados:
            print(f"{ticket.id:<6} {ticket.titulo:<30} {ticket.status.value:<15} {ticket.solicitante.nome:<20}")
        print()


# ===== EXEMPLO DE USO =====
if __name__ == "__main__":
    print("\n🎫 SISTEMA DE TICKETS - DEMO\n")
    
    # Criar sistema
    sistema = SistemaTickets()
    
    # Criar equipes de TI
    equipe_pc = EquipeTI(TipoEquipe.PC)
    equipe_impressora = EquipeTI(TipoEquipe.IMPRESSORA)
    sistema.equipes.extend([equipe_pc, equipe_impressora])
    
    # Criar usuários
    funcionario1 = Funcionario(1, "João Silva", "joao@empresa.com", "Financeiro")
    admin = Administrador(2, "Maria Santos", "maria@empresa.com")
    tecnico_pc = FuncionarioTI(3, "Carlos Tech", "carlos@empresa.com", equipe_pc)
    equipe_pc.adicionar_funcionario(tecnico_pc)
    
    sistema.usuarios.extend([funcionario1, admin, tecnico_pc])
    
    # ===== FLUXO COMPLETO =====
    print("\n📝 CENÁRIO 1: Fluxo Completo de Ticket")
    print("-" * 60)
    
    # 1. Funcionário abre ticket
    ticket1 = funcionario1.abrir_ticket(
        "Computador não liga",
        "Meu computador não está ligando desde ontem"
    )
    sistema.adicionar_ticket(ticket1)
    
    # 2. Funcionário adiciona mais informações
    funcionario1.enviar_mensagem(ticket1, "Já tentei trocar o cabo de energia")
    
    # 3. Admin analisa
    admin.analisar_ticket(ticket1)
    
    # 4. Admin atribui para equipe
    admin.atribuir_equipe(ticket1, equipe_pc)
    
    # 5. Admin comenta
    admin.enviar_mensagem(ticket1, "Ticket atribuído para equipe de PC")
    
    # 6. Técnico responde
    tecnico_pc.enviar_mensagem(ticket1, "Vou verificar o equipamento")
    
    # 7. Técnico resolve e Admin fecha
    tecnico_pc.enviar_mensagem(ticket1, "Fonte queimada, troquei por uma nova")
    admin.fechar_ticket(ticket1, "Problema resolvido - Fonte trocada")
    
    # 8. Técnico arquiva
    tecnico_pc.arquivar_ticket(ticket1)
    
    # Exibir detalhes
    ticket1.exibir_detalhes()
    
    # ===== OUTROS CENÁRIOS =====
    print("\n📝 CENÁRIO 2: Admin Exclui Ticket Duplicado")
    print("-" * 60)
    
    ticket2 = funcionario1.abrir_ticket(
        "Impressora travada",
        "A impressora está com papel preso"
    )
    sistema.adicionar_ticket(ticket2)
    
    admin.enviar_mensagem(ticket2, "Ticket duplicado, já existe outro aberto")
    admin.excluir_ticket(ticket2, sistema)
    
    # ===== LISTAGEM =====
    print("\n📋 LISTA DE TICKETS NO SISTEMA")
    print("-" * 60)
    sistema.listar_tickets()
    
    print("\n✅ Demo concluída!")