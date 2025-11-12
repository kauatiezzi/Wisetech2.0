"""
APLICAÇÃO WEB - Sistema de Tickets
Interface visual e interativa
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session
from sistema_tickets import *
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'chave-secreta-sistema-tickets-2025'

# ===== DADOS GLOBAIS (em produção, use banco de dados) =====
sistema = SistemaTickets()

# Criar equipes
equipe_pc = EquipeTI(TipoEquipe.PC)
equipe_impressora = EquipeTI(TipoEquipe.IMPRESSORA)
equipe_rede = EquipeTI(TipoEquipe.REDE)
equipe_software = EquipeTI(TipoEquipe.SOFTWARE)
sistema.equipes = [equipe_pc, equipe_impressora, equipe_rede, equipe_software]

# Criar usuários de exemplo
func1 = Funcionario(1, "João Silva", "joao@empresa.com", "Financeiro")
func2 = Funcionario(2, "Ana Costa", "ana@empresa.com", "RH")
admin1 = Administrador(3, "Maria Santos", "maria@empresa.com")
tec1 = FuncionarioTI(4, "Carlos Tech", "carlos@empresa.com", equipe_pc)
tec2 = FuncionarioTI(5, "Paula Print", "paula@empresa.com", equipe_impressora)
tec3 = FuncionarioTI(6, "Roberto Rede", "roberto@empresa.com", equipe_rede)

equipe_pc.adicionar_funcionario(tec1)
equipe_impressora.adicionar_funcionario(tec2)
equipe_rede.adicionar_funcionario(tec3)

sistema.usuarios = [func1, func2, admin1, tec1, tec2, tec3]

# Criar alguns tickets de exemplo
ticket_exemplo = func1.abrir_ticket("Computador lento", "Meu PC está muito lento desde ontem")
sistema.adicionar_ticket(ticket_exemplo)


# ===== FUNÇÕES AUXILIARES =====
def get_usuario_logado():
    """Retorna o usuário logado baseado na sessão"""
    if 'usuario_id' in session:
        for usuario in sistema.usuarios:
            if usuario.id == session['usuario_id']:
                return usuario
    return None


def get_cor_status(status):
    """Retorna a cor do badge baseado no status"""
    cores = {
        StatusTicket.ABERTO: 'primary',
        StatusTicket.EM_ANALISE: 'info',
        StatusTicket.ATRIBUIDO: 'warning',
        StatusTicket.FECHADO: 'success',
        StatusTicket.ARQUIVADO: 'secondary'
    }
    return cores.get(status, 'secondary')


# ===== ROTAS =====
@app.route('/')
def index():
    """Página inicial - Login"""
    if 'usuario_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html', usuarios=sistema.usuarios)


@app.route('/login', methods=['POST'])
def login():
    """Processa o login"""
    usuario_id = int(request.form.get('usuario_id'))
    session['usuario_id'] = usuario_id
    flash('Login realizado com sucesso!', 'success')
    return redirect(url_for('dashboard'))


@app.route('/logout')
def logout():
    """Faz logout"""
    session.pop('usuario_id', None)
    flash('Logout realizado!', 'info')
    return redirect(url_for('index'))


@app.route('/dashboard')
def dashboard():
    """Dashboard principal"""
    usuario = get_usuario_logado()
    if not usuario:
        return redirect(url_for('index'))
    
    # Filtrar tickets baseado no tipo de usuário
    if isinstance(usuario, FuncionarioTI):
        # Técnico vê apenas tickets da SUA equipe
        tickets_visiveis = [t for t in sistema.tickets 
                           if t.equipe_atribuida and t.equipe_atribuida.tipo == usuario.equipe.tipo]
    elif isinstance(usuario, Funcionario) and not isinstance(usuario, (Administrador, FuncionarioTI)):
        # Funcionário vê APENAS seus próprios tickets
        tickets_visiveis = [t for t in sistema.tickets if t.solicitante.id == usuario.id]
    else:
        # Admin vê todos
        tickets_visiveis = sistema.tickets
    
    # Estatísticas
    total_tickets = len(tickets_visiveis)
    tickets_abertos = len([t for t in tickets_visiveis if t.status == StatusTicket.ABERTO])
    
    if isinstance(usuario, Funcionario) and not isinstance(usuario, (Administrador, FuncionarioTI)):
        tickets_meus = len(tickets_visiveis)  # Funcionário: todos visíveis são dele
    elif isinstance(usuario, FuncionarioTI):
        tickets_meus = len([t for t in tickets_visiveis if t.equipe_atribuida and t.equipe_atribuida.tipo == usuario.equipe.tipo])
    else:
        tickets_meus = total_tickets
    
    return render_template('dashboard.html', 
                         usuario=usuario,
                         total_tickets=total_tickets,
                         tickets_abertos=tickets_abertos,
                         tickets_meus=tickets_meus,
                         tickets=tickets_visiveis,
                         get_cor_status=get_cor_status)


@app.route('/ticket/novo', methods=['GET', 'POST'])
def novo_ticket():
    """Criar novo ticket"""
    usuario = get_usuario_logado()
    if not usuario:
        return redirect(url_for('index'))
    
    if not isinstance(usuario, Funcionario):
        flash('Apenas funcionários podem abrir tickets!', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        descricao = request.form.get('descricao')
        
        ticket = usuario.abrir_ticket(titulo, descricao)
        sistema.adicionar_ticket(ticket)
        
        flash(f'Ticket #{ticket.id} criado com sucesso!', 'success')
        return redirect(url_for('ver_ticket', ticket_id=ticket.id))
    
    return render_template('novo_ticket.html', usuario=usuario)


@app.route('/ticket/<int:ticket_id>')
def ver_ticket(ticket_id):
    """Ver detalhes do ticket"""
    usuario = get_usuario_logado()
    if not usuario:
        return redirect(url_for('index'))
    
    ticket = sistema.buscar_ticket(ticket_id)
    if not ticket:
        flash('Ticket não encontrado!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Controle de acesso
    if isinstance(usuario, FuncionarioTI):
        # Técnicos só veem tickets da SUA equipe
        if not ticket.equipe_atribuida or ticket.equipe_atribuida.tipo != usuario.equipe.tipo:
            flash('Você não tem permissão para ver este ticket!', 'warning')
            return redirect(url_for('dashboard'))
    elif isinstance(usuario, Funcionario) and not isinstance(usuario, (Administrador, FuncionarioTI)):
        # Funcionários só veem SEUS próprios tickets
        if ticket.solicitante.id != usuario.id:
            flash('Você não tem permissão para ver este ticket!', 'warning')
            return redirect(url_for('dashboard'))
    
    return render_template('ver_ticket.html', 
                         usuario=usuario,
                         ticket=ticket,
                         equipes=sistema.equipes,
                         get_cor_status=get_cor_status)


@app.route('/ticket/<int:ticket_id>/mensagem', methods=['POST'])
def enviar_mensagem(ticket_id):
    """Enviar mensagem no chat do ticket"""
    usuario = get_usuario_logado()
    if not usuario:
        return redirect(url_for('index'))
    
    ticket = sistema.buscar_ticket(ticket_id)
    if not ticket:
        flash('Ticket não encontrado!', 'danger')
        return redirect(url_for('dashboard'))
    
    mensagem = request.form.get('mensagem')
    if mensagem:
        ticket.adicionar_mensagem(usuario, mensagem)
        flash('Mensagem enviada!', 'success')
    
    return redirect(url_for('ver_ticket', ticket_id=ticket_id))


@app.route('/ticket/<int:ticket_id>/analisar', methods=['POST'])
def analisar_ticket(ticket_id):
    """Admin analisa o ticket"""
    usuario = get_usuario_logado()
    if not usuario or not isinstance(usuario, Administrador):
        flash('Apenas administradores podem analisar tickets!', 'danger')
        return redirect(url_for('dashboard'))
    
    ticket = sistema.buscar_ticket(ticket_id)
    if ticket:
        usuario.analisar_ticket(ticket)
        flash(f'Ticket #{ticket_id} em análise!', 'success')
    
    return redirect(url_for('ver_ticket', ticket_id=ticket_id))


@app.route('/ticket/<int:ticket_id>/atribuir', methods=['POST'])
def atribuir_ticket(ticket_id):
    """Admin atribui ticket para equipe"""
    usuario = get_usuario_logado()
    if not usuario or not isinstance(usuario, Administrador):
        flash('Apenas administradores podem atribuir tickets!', 'danger')
        return redirect(url_for('dashboard'))
    
    ticket = sistema.buscar_ticket(ticket_id)
    equipe_tipo = request.form.get('equipe')
    
    if ticket and equipe_tipo:
        equipe = next((e for e in sistema.equipes if e.tipo.value == equipe_tipo), None)
        if equipe:
            usuario.atribuir_equipe(ticket, equipe)
            flash(f'Ticket atribuído para equipe {equipe.tipo.value}!', 'success')
    
    return redirect(url_for('ver_ticket', ticket_id=ticket_id))


@app.route('/ticket/<int:ticket_id>/fechar', methods=['POST'])
def fechar_ticket(ticket_id):
    """Admin ou Técnico da equipe fecha o ticket"""
    usuario = get_usuario_logado()
    ticket = sistema.buscar_ticket(ticket_id)
    
    # Verificar permissões
    pode_fechar = False
    if isinstance(usuario, Administrador):
        pode_fechar = True
    elif isinstance(usuario, FuncionarioTI):
        # Técnico só pode fechar se o ticket foi atribuído para SUA equipe
        if ticket and ticket.equipe_atribuida and ticket.equipe_atribuida.tipo == usuario.equipe.tipo:
            pode_fechar = True
    
    if not pode_fechar:
        flash('Você não tem permissão para fechar este ticket!', 'danger')
        return redirect(url_for('dashboard'))
    
    motivo = request.form.get('motivo', 'Problema resolvido')
    
    if ticket:
        if isinstance(usuario, Administrador):
            usuario.fechar_ticket(ticket, motivo)
        else:
            # Técnico fecha diretamente
            ticket.status = StatusTicket.FECHADO
            ticket.data_fechamento = datetime.now()
            ticket.adicionar_mensagem(usuario, f"Ticket fechado. Motivo: {motivo}")
            print(f"✓ Ticket #{ticket_id} fechado por {usuario.nome} (Técnico)")
        
        flash(f'Ticket #{ticket_id} fechado!', 'success')
    
    return redirect(url_for('ver_ticket', ticket_id=ticket_id))


@app.route('/ticket/<int:ticket_id>/arquivar', methods=['POST'])
def arquivar_ticket(ticket_id):
    """Técnico arquiva o ticket da sua equipe"""
    usuario = get_usuario_logado()
    if not usuario or not isinstance(usuario, FuncionarioTI):
        flash('Apenas técnicos de TI podem arquivar tickets!', 'danger')
        return redirect(url_for('dashboard'))
    
    ticket = sistema.buscar_ticket(ticket_id)
    
    # Verificar se o ticket pertence à equipe do técnico
    if ticket and ticket.equipe_atribuida and ticket.equipe_atribuida.tipo != usuario.equipe.tipo:
        flash('Você só pode arquivar tickets da sua equipe!', 'danger')
        return redirect(url_for('dashboard'))
    
    if ticket:
        usuario.arquivar_ticket(ticket)
        flash(f'Ticket #{ticket_id} arquivado!', 'success')
    
    return redirect(url_for('ver_ticket', ticket_id=ticket_id))


@app.route('/ticket/<int:ticket_id>/excluir', methods=['POST'])
def excluir_ticket(ticket_id):
    """Admin exclui o ticket"""
    usuario = get_usuario_logado()
    if not usuario or not isinstance(usuario, Administrador):
        flash('Apenas administradores podem excluir tickets!', 'danger')
        return redirect(url_for('dashboard'))
    
    if sistema.excluir_ticket(ticket_id):
        flash(f'Ticket #{ticket_id} excluído!', 'success')
    else:
        flash('Erro ao excluir ticket!', 'danger')
    
    return redirect(url_for('dashboard'))


@app.route('/equipes')
def listar_equipes():
    """Lista todas as equipes"""
    usuario = get_usuario_logado()
    if not usuario:
        return redirect(url_for('index'))
    
    return render_template('equipes.html', 
                         usuario=usuario,
                         equipes=sistema.equipes)


# ===== FILTROS JINJA =====
@app.template_filter('tipo_usuario')
def tipo_usuario(usuario):
    """Retorna o tipo do usuário"""
    if isinstance(usuario, Administrador):
        return "Administrador"
    elif isinstance(usuario, FuncionarioTI):
        return "Técnico de TI"
    elif isinstance(usuario, Funcionario):
        return "Funcionário"
    return "Usuário"


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🎫 WISETECH 2.0 - Interface Web")
    print("Introduzindo o futuro a uma antiga aplicação")
    print("="*60)
    print("\n🌐 Acesse: http://127.0.0.1:5000")
    print("\n👥 Usuários disponíveis:")
    print("   - João Silva (Funcionário)")
    print("   - Ana Costa (Funcionário)")
    print("   - Maria Santos (Administrador)")
    print("   - Carlos Tech (Técnico TI - PC)")
    print("   - Paula Print (Técnico TI - Impressora)")
    print("   - Roberto Rede (Técnico TI - Rede)")
    print("\n✨ Faça login e teste o sistema!")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)