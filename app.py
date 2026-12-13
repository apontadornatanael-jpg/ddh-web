import os, json, hmac, hashlib, secrets, sqlite3
from datetime import date, datetime, time
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title='DDH | Gestão de Sondagem', page_icon='⛏️', layout='wide', initial_sidebar_state='expanded')

ATIVIDADES = {

    # Horas Não Mecânicas (1 a 14)
    "1": ("Horas Não Mecânicas", "Acesso interrompido / chuva"),
    "2": ("Horas Não Mecânicas", "Aguardando materiais"),
    "3": ("Horas Não Mecânicas", "Aguardando água"),
    "4": ("Horas Não Mecânicas", "Aguardando definição do cliente"),
    "5": ("Horas Não Mecânicas", "Aguardando definição da supervisão"),
    "6": ("Horas Não Mecânicas", "Aguardando instrumento de medição"),
    "7": ("Horas Não Mecânicas", "Aguardando liberação praça / galeria"),
    "8": ("Horas Não Mecânicas", "Aguardando pessoal / trajeto"),
    "9": ("Horas Não Mecânicas", "Aguardando rede elétrica / energia"),
    "10": ("Horas Não Mecânicas", "Aguardando transporte para mudança"),
    "11": ("Horas Não Mecânicas", "Refeição"),
    "12": ("Horas Não Mecânicas", "Limpando equipamento"),
    "13": ("Horas Não Mecânicas", "Lubrificação / abastecimento"),
    "14": ("Horas Não Mecânicas", "Outros (descrever)"),
    # Horas Produtivas (15 a 29)
    "15": ("Horas Produtivas", "Cimento / aguardando cura cimento"),
    "16": ("Horas Produtivas", "Desc./sub. hastes / manobra"),
    "17": ("Horas Produtivas", "Embuchando / iniciando furo / convencional"),
    "18": ("Horas Produtivas", "Perfurando rocha / furando"),
    "19": ("Horas Produtivas", "Pescando testemunhos / tirando camisa"),
    "20": ("Horas Produtivas", "Hastes presas / lavando furo"),
    "21": ("Horas Produtivas", "Inspeção / organização / reunião SSMA"),
    "22": ("Horas Produtivas", "Instalando cunha / desviando / destruindo"),
    "23": ("Horas Produtivas", "Medindo desvio"),
    "24": ("Horas Produtivas", "Mudando sonda"),
    "25": ("Horas Produtivas", "Preparando lama"),
    "26": ("Horas Produtivas", "Manobra tr. coroa / pesc. material / pass. matriz"),
    "27": ("Horas Produtivas", "Recortando furo"),
    "28": ("Horas Produtivas", "Revest. / sacando / tr. mordentes / tamp. fenda"),
    "29": ("Horas Produtivas", "Outros (descrever)"),
    # Horas Mecânicas (30 a 55)
    "30": ("Horas Mecânicas", "Com coluna perf. / pescando hastes"),
    "31": ("Horas Mecânicas", "Com em cabos de aço"),
    "32": ("Horas Mecânicas", "Com cabeça d'água / alimentador"),
    "33": ("Horas Mecânicas", "Aguardando mecânico"),
    "34": ("Horas Mecânicas", "Aguardando peças"),
    "35": ("Horas Mecânicas", "Alternador / bateria / sensores / sist. elétrico"),
    "36": ("Horas Mecânicas", "Com bomba de recalque MT140 / MT200 / e etc."),
    "37": ("Horas Mecânicas", "Com bomba hidráulica"),
    "38": ("Horas Mecânicas", "Com bomba injetora"),
    "39": ("Horas Mecânicas", "Com cabeçote / fuso"),
    "40": ("Horas Mecânicas", "Com câmbio / cardan"),
    "41": ("Horas Mecânicas", "Com cilindro / pistão hidráulico"),
    "42": ("Horas Mecânicas", "Com comando hidráulico"),
    "43": ("Horas Mecânicas", "Com embreagem"),
    "44": ("Horas Mecânicas", "Com guincho / freios"),
    "45": ("Horas Mecânicas", "Com mandril hidráulico / mecânico"),
    "46": ("Horas Mecânicas", "Com motor bomba"),
    "47": ("Horas Mecânicas", "Com motor da sonda / radiador"),
    "48": ("Horas Mecânicas", "Com no motor de partida"),
    "49": ("Horas Mecânicas", "Com pinhão coroa / coroa transmissão"),
    "50": ("Horas Mecânicas", "Com sistema wire line"),
    "51": ("Horas Mecânicas", "Com torre / chassis / roldanas"),
    "52": ("Horas Mecânicas", "Preventiva"),
    "53": ("Horas Mecânicas", "Subst. correias / mangueiras / filtros"),
    "54": ("Horas Mecânicas", "Subst. instrumentos / manômetros"),
    "55": ("Horas Mecânicas", "Com vazamentos"),
}
MATERIAIS = [('diesel_l','Diesel (L)'),('soda_ash','Soda Ash (Barrilha)'),('bentonita','Bentonita'),('ezee_trol','Ezee Trol (Celutrol)'),('amc_cr650','AMC CR650 (Supervis)'),('amc_super_lube','AMC Super Lube (Óleo de Corte)'),('amc_rod_grease','AMC Rod Grease / Xtra Tracky (Hastes)')]

st.markdown('''<style>
:root{--bg:#f5f3ef;--ink:#242a31;--muted:#68717d;--brand:#315b75;--line:#e2e5e8}
.stApp{background:var(--bg)} [data-testid="stSidebar"]{background:#e8e5df}
.block-container{padding-top:1.5rem;max-width:1500px}
.ddh-head{background:#203b50;color:white;padding:20px 24px;border-radius:14px;margin-bottom:18px}
.ddh-head small{color:#cbd5df}.kpi{background:white;border:1px solid var(--line);border-radius:12px;padding:16px}
.kpi b{font-size:25px;color:#203b50}.kpi span{color:#68717d;font-size:12px}
.stButton>button[kind="primary"]{background:#315b75;border-color:#315b75}
</style>''', unsafe_allow_html=True)

DB_URL=os.getenv('DATABASE_URL','').strip()
if DB_URL.startswith('postgres://'): DB_URL=DB_URL.replace('postgres://','postgresql://',1)
if DB_URL.startswith('postgresql://') and '+psycopg' not in DB_URL: DB_URL=DB_URL.replace('postgresql://','postgresql+psycopg://',1)

# SQLAlchemy keeps the same data layer compatible with local SQLite and hosted PostgreSQL.
try:
    from sqlalchemy import create_engine, text
    URL=DB_URL or 'sqlite:///ddh.db'
    engine=create_engine(URL, pool_pre_ping=True, connect_args={'check_same_thread':False} if URL.startswith('sqlite') else {})
    def q(sql, params=None):
        with engine.begin() as c: return c.execute(text(sql), params or {})
    def rows(sql, params=None):
        with engine.connect() as c: return [dict(x._mapping) for x in c.execute(text(sql),params or {})]
    def one(sql, params=None):
        r=rows(sql,params); return r[0] if r else None
    def init_db():
        id_col = 'INTEGER PRIMARY KEY AUTOINCREMENT' if engine.dialect.name == 'sqlite' else 'BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY'
        stmts=[
        f'''CREATE TABLE IF NOT EXISTS users (id {id_col}, nome TEXT NOT NULL, username TEXT UNIQUE NOT NULL, cargo TEXT, perfil TEXT NOT NULL, ativo INTEGER NOT NULL DEFAULT 1, salt TEXT NOT NULL, senha_hash TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)''',
        f'''CREATE TABLE IF NOT EXISTS boletins (id {id_col}, data TEXT, turno TEXT, sonda TEXT, cliente TEXT, projeto TEXT, alvo TEXT, sondador TEXT, auxiliar_1 TEXT, auxiliar_2 TEXT, auxiliar_3 TEXT, responsavel TEXT, cabecalho TEXT NOT NULL, materiais TEXT NOT NULL, status TEXT DEFAULT 'Lançado', criado_por INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP)''',
        f'''CREATE TABLE IF NOT EXISTS manobras (id {id_col}, boletim_id INTEGER NOT NULL, item INTEGER, cod TEXT, categoria TEXT, atividade TEXT, num_av TEXT, h_de TEXT, h_ate TEXT, duracao REAL DEFAULT 0, de REAL DEFAULT 0, ate REAL DEFAULT 0, avanco REAL DEFAULT 0, rec_m REAL DEFAULT 0, rec_pct REAL DEFAULT 0, caixa TEXT, coroa TEXT, diametro TEXT, orientacao TEXT, obs_teste TEXT, dip TEXT, obs TEXT, FOREIGN KEY(boletim_id) REFERENCES boletins(id))'''
        ]
        for s in stmts: q(s)
    init_db()
except Exception as e:
    st.error('Não foi possível inicializar o banco de dados. Confira as dependências e a variável DATABASE_URL.')
    st.exception(e); st.stop()


def hash_pwd(pwd, salt=None):
    salt=salt or secrets.token_hex(16)
    d=hashlib.pbkdf2_hmac('sha256',pwd.encode(),bytes.fromhex(salt),310000).hex()
    return salt, f'pbkdf2_sha256$310000${d}'
def check_pwd(pwd,salt,stored):
    try:
        _,it,d=stored.split('$',2); actual=hashlib.pbkdf2_hmac('sha256',pwd.encode(),bytes.fromhex(salt),int(it)).hex()
        return hmac.compare_digest(actual,d)
    except Exception:return False

def money(v):
    try:return float(str(v or '0').replace('.','').replace(',','.'))
    except:return 0.0

def header():
    st.markdown('<div class="ddh-head"><small>GESTÃO OPERACIONAL • SONDAGEM</small><h2 style="margin:4px 0">DDH | Diário de Sondagem</h2><div>Registro operacional centralizado para equipes de campo e escritório</div></div>',unsafe_allow_html=True)

if 'user' not in st.session_state: st.session_state.user=None
users_count=one('SELECT COUNT(*) n FROM users')['n']
if users_count==0:
    header(); st.subheader('Configuração inicial — criar administrador')
    st.info('Crie o primeiro usuário administrador. Não existe senha padrão no sistema.')
    with st.form('first_admin'):
        nome=st.text_input('Nome completo'); username=st.text_input('Usuário').strip().lower(); pwd=st.text_input('Senha',type='password'); pwd2=st.text_input('Confirmar senha',type='password')
        ok=st.form_submit_button('Criar administrador',type='primary')
    if ok:
        if not nome or not username or len(pwd)<8: st.error('Preencha os campos e use uma senha com pelo menos 8 caracteres.')
        elif pwd!=pwd2: st.error('As senhas não conferem.')
        else:
            salt,d=hash_pwd(pwd); q('INSERT INTO users(nome,username,cargo,perfil,ativo,salt,senha_hash) VALUES(:n,:u,:c,:p,1,:s,:h)',{'n':nome,'u':username,'c':'Administrador','p':'Administrador','s':salt,'h':d})
            st.success('Administrador criado. Atualize a página para entrar.'); st.stop()
    st.stop()

if st.session_state.user is None:
    header(); st.subheader('Acesso ao DDH')
    with st.form('login'):
        u=st.text_input('Usuário').strip().lower(); p=st.text_input('Senha',type='password'); go=st.form_submit_button('Entrar',type='primary',use_container_width=True)
    if go:
        user=one('SELECT * FROM users WHERE username=:u AND ativo=1',{'u':u})
        if user and check_pwd(p,user['salt'],user['senha_hash']): st.session_state.user=user; st.rerun()
        else: st.error('Usuário ou senha inválidos, ou usuário inativo.')
    st.stop()

user=st.session_state.user; perfil=user['perfil']; is_admin=perfil=='Administrador'; is_office=perfil in ('Administrador','Escritório')
with st.sidebar:
    st.markdown('### DDH')
    st.write(f"**{user['nome']}**")
    st.caption(f"{perfil} • {user['cargo'] or 'Colaborador'}")
    page=st.radio('Navegação',['Visão geral','Novo boletim','Boletins lançados','Colaboradores'] if is_admin else (['Visão geral','Novo boletim','Boletins lançados','Colaboradores'] if is_office else ['Novo boletim','Meus lançamentos']),label_visibility='collapsed')
    if st.button('Sair',use_container_width=True): st.session_state.user=None; st.rerun()

header()

if page=='Visão geral':
    data=rows('SELECT * FROM boletins ORDER BY id DESC')
    total=len(data); man=one('SELECT COUNT(*) n, COALESCE(SUM(avanco),0) av, COALESCE(SUM(rec_m),0) rec, COALESCE(SUM(duracao),0) horas FROM manobras')
    k=st.columns(4)
    for col,label,val in zip(k,['Boletins lançados','Manobras registradas','Avanço total (m)','Horas registradas'],[total,man['n'],f"{man['av']:.2f}",f"{man['horas']:.2f}"]):
        with col: st.markdown(f'<div class="kpi"><span>{label}</span><br><b>{val}</b></div>',unsafe_allow_html=True)
    st.subheader('Últimos boletins')
    if data: st.dataframe(pd.DataFrame([{k:b.get(k) for k in ['id','data','turno','sonda','cliente','projeto','alvo','responsavel','status']} for b in data[:20]]),use_container_width=True,hide_index=True)
    else: st.info('Ainda não há boletins cadastrados.')
    if data:
        df=pd.DataFrame(data); st.subheader('Boletins por sonda'); st.bar_chart(df.groupby('sonda').size().rename('Boletins'))

elif page=='Novo boletim':
    st.subheader('Novo boletim de sondagem')
    with st.form('boletim'):
        st.markdown('#### Identificação')
        a,b,c,d=st.columns(4)
        with a: dt=st.date_input('Data',date.today()); sonda=st.text_input('Sonda *')
        with b: turno=st.selectbox('Turno',['Dia','Noite','Administrativo']); cliente=st.text_input('Cliente')
        with c: projeto=st.text_input('Projeto'); alvo=st.text_input('Alvo')
        with d: sondador=st.text_input('Sondador'); resp=st.text_input('Responsável pelo lançamento',value=user['nome'])
        st.markdown('#### Equipe')
        e1,e2,e3=st.columns(3)
        with e1: aux1=st.text_input('Auxiliar 1')
        with e2: aux2=st.text_input('Auxiliar 2')
        with e3: aux3=st.text_input('Auxiliar 3')
        st.markdown('#### Dados técnicos')
        tech={}
        fields=[('qtd_folhas','Qtd. folhas'),('inclinacao','Inclinação'),('azimute','Azimute'),('cota','Cota'),('coordenadas','Este / Norte'),('prof_perda_agua','Profundidade perda d’água'),('prof_revest','Revestimento (m)'),('alt_sonda','Altura sonda'),('qtd_hastes','Qtd. hastes'),('sobra','Sobra'),('barrilete','Barrilete'),('horimetro_inicio','Horímetro início'),('horimetro_fim','Horímetro fim')]
        for start in range(0,len(fields),4):
            cs=st.columns(4)
            for col,(key,label) in zip(cs,fields[start:start+4]): tech[key]=col.text_input(label)
        if tech.get('horimetro_inicio') and tech.get('horimetro_fim'):
            diff=money(tech['horimetro_fim'])-money(tech['horimetro_inicio']); st.caption(f'Diferença do horímetro: {diff:.2f} h')
        st.markdown('#### Materiais consumidos')
        mats={}
        for start in range(0,len(MATERIAIS),4):
            cs=st.columns(4)
            for col,(key,label) in zip(cs,MATERIAIS[start:start+4]): mats[key]=col.text_input(label,'0')
        st.markdown('#### Manobras')
        n=st.number_input('Quantidade de manobras neste boletim',min_value=0,max_value=100,step=1,value=1)
        manobras=[]
        for i in range(int(n)):
            with st.expander(f'Manobra {i+1}',expanded=(i==0)):
                x=st.columns(4)
                cod=x[0].selectbox('Código da atividade',list(ATIVIDADES),format_func=lambda z:f'{z} — {ATIVIDADES[z][1]}',key=f'cod{i}')
                cat,atividade=ATIVIDADES[cod]
                num=x[1].text_input('Nº avanço',key=f'num{i}'); hde=x[2].text_input('Hora de',key=f'hde{i}'); hate=x[3].text_input('Hora até',key=f'hate{i}')
                y=st.columns(4)
                dur=y[0].number_input('Duração (h)',min_value=0.0,step=.25,key=f'dur{i}'); de=y[1].number_input('De (m)',min_value=0.0,step=.1,key=f'de{i}'); ate=y[2].number_input('Até (m)',min_value=0.0,step=.1,key=f'ate{i}'); rec=y[3].number_input('Recuperado (m)',min_value=0.0,step=.1,key=f'rec{i}')
                z=st.columns(4)
                caixa=z[0].text_input('Caixa Nº',key=f'cx{i}'); coroa=z[1].text_input('Coroa',key=f'cr{i}'); diam=z[2].text_input('Diâmetro',key=f'di{i}'); orient=z[3].text_input('Orientação',key=f'or{i}')
                zz=st.columns(3); dip=zz[0].text_input('DIP',key=f'dip{i}'); obs_t=zz[1].text_input('Observação do teste',key=f'obst{i}'); obs=zz[2].text_input('Descrição / observação',key=f'obs{i}')
                av=max(0,ate-de); pct=(rec/av*100) if av else 0
                st.caption(f'Avanço calculado: {av:.2f} m • Recuperação: {pct:.1f}% • {cat}')
                manobras.append({'item':i+1,'cod':cod,'categoria':cat,'atividade':atividade,'num_av':num,'h_de':hde,'h_ate':hate,'duracao':dur,'de':de,'ate':ate,'avanco':av,'rec_m':rec,'rec_pct':pct,'caixa':caixa,'coroa':coroa,'diametro':diam,'orientacao':orient,'dip':dip,'obs_teste':obs_t,'obs':obs})
        save=st.form_submit_button('Salvar boletim completo',type='primary',use_container_width=True)
    if save:
        if not sonda.strip(): st.error('Informe a sonda.')
        elif any(m['ate']<m['de'] for m in manobras): st.error('Há manobra com profundidade final menor que a inicial.')
        elif any(m['rec_m']>m['avanco'] and m['avanco']>0 for m in manobras): st.warning('Há recuperação maior que o avanço. Confira os valores.')
        else:
            cab={'data':str(dt),'turno':turno,'sonda':sonda,'cliente':cliente,'projeto':projeto,'alvo':alvo,'sondador':sondador,'auxiliar_1':aux1,'auxiliar_2':aux2,'auxiliar_3':aux3,'responsavel_lancamento':resp,**tech}
            r=q('INSERT INTO boletins(data,turno,sonda,cliente,projeto,alvo,sondador,auxiliar_1,auxiliar_2,auxiliar_3,responsavel,cabecalho,materiais,criado_por) VALUES(:data,:turno,:sonda,:cliente,:projeto,:alvo,:sondador,:a1,:a2,:a3,:resp,:cab,:mat,:uid) RETURNING id',{'data':str(dt),'turno':turno,'sonda':sonda,'cliente':cliente,'projeto':projeto,'alvo':alvo,'sondador':sondador,'a1':aux1,'a2':aux2,'a3':aux3,'resp':resp,'cab':json.dumps(cab,ensure_ascii=False),'mat':json.dumps({k:money(v) for k,v in mats.items()}),'uid':user['id']})
            bid=r.scalar_one()
            for m in manobras:
                q('INSERT INTO manobras(boletim_id,item,cod,categoria,atividade,num_av,h_de,h_ate,duracao,de,ate,avanco,rec_m,rec_pct,caixa,coroa,diametro,orientacao,obs_teste,dip,obs) VALUES(:bid,:item,:cod,:cat,:ativ,:num,:hd,:ha,:dur,:de,:ate,:av,:rec,:pct,:cx,:cr,:di,:ori,:ot,:dip,:obs)',{'bid':bid,'item':m['item'],'cod':m['cod'],'cat':m['categoria'],'ativ':m['atividade'],'num':m['num_av'],'hd':m['h_de'],'ha':m['h_ate'],'dur':m['duracao'],'de':m['de'],'ate':m['ate'],'av':m['avanco'],'rec':m['rec_m'],'pct':m['rec_pct'],'cx':m['caixa'],'cr':m['coroa'],'di':m['diametro'],'ori':m['orientacao'],'ot':m['obs_teste'],'dip':m['dip'],'obs':m['obs']})
            st.success(f'Boletim #{bid} salvo com sucesso.'); st.rerun()

elif page in ('Boletins lançados','Meus lançamentos'):
    st.subheader('Boletins lançados')
    if page=='Meus lançamentos': data=rows('SELECT * FROM boletins WHERE criado_por=:u ORDER BY id DESC',{'u':user['id']})
    else: data=rows('SELECT * FROM boletins ORDER BY id DESC')
    if not data: st.info('Nenhum boletim encontrado.')
    else:
        df=pd.DataFrame([{k:b.get(k) for k in ['id','data','turno','sonda','cliente','projeto','alvo','responsavel','status']} for b in data])
        st.dataframe(df,use_container_width=True,hide_index=True)
        ids=[b['id'] for b in data]; selected=st.selectbox('Consultar boletim',ids,format_func=lambda i:next(f"#{b['id']} • {b['data']} • {b['sonda']} • {b['alvo']}" for b in data if b['id']==i))
        b=next(x for x in data if x['id']==selected); cab=json.loads(b['cabecalho']); mats=json.loads(b['materiais']); ms=rows('SELECT * FROM manobras WHERE boletim_id=:id ORDER BY item',{'id':selected})
        with st.expander('Cabeçalho e materiais',expanded=True):
            st.json(cab); st.write('Materiais'); st.dataframe(pd.DataFrame([{'Material':label,'Quantidade':mats.get(key,0)} for key,label in MATERIAIS]),hide_index=True,use_container_width=True)
        st.write('Manobras'); st.dataframe(pd.DataFrame(ms),hide_index=True,use_container_width=True)
        csv=pd.DataFrame(ms).to_csv(index=False).encode('utf-8-sig')
        st.download_button('Exportar manobras CSV',csv,file_name=f'DDH_boletim_{selected}.csv',mime='text/csv')
        if is_admin and st.button('Excluir este boletim',type='secondary'):
            q('DELETE FROM manobras WHERE boletim_id=:id',{'id':selected}); q('DELETE FROM boletins WHERE id=:id',{'id':selected}); st.success('Boletim excluído.'); st.rerun()

elif page=='Colaboradores':
    st.subheader('Gestão de colaboradores')
    if is_admin:
        with st.form('new_user'):
            c=st.columns(4); nome=c[0].text_input('Nome'); username=c[1].text_input('Usuário').strip().lower(); cargo=c[2].text_input('Cargo'); perfil2=c[3].selectbox('Perfil',['Campo','Escritório','Administrador'])
            senha=st.text_input('Senha inicial',type='password'); add=st.form_submit_button('Cadastrar colaborador',type='primary')
        if add:
            if not nome or not username or len(senha)<8: st.error('Preencha nome, usuário e senha com pelo menos 8 caracteres.')
            elif one('SELECT id FROM users WHERE username=:u',{'u':username}): st.error('Este usuário já existe.')
            else:
                salt,d=hash_pwd(senha); q('INSERT INTO users(nome,username,cargo,perfil,ativo,salt,senha_hash) VALUES(:n,:u,:c,:p,1,:s,:h)',{'n':nome,'u':username,'c':cargo,'p':perfil2,'s':salt,'h':d}); st.success('Colaborador cadastrado.'); st.rerun()
    us=rows('SELECT id,nome,username,cargo,perfil,ativo,created_at FROM users ORDER BY nome')
    st.dataframe(pd.DataFrame(us),hide_index=True,use_container_width=True)
    if is_admin and us:
        uid=st.selectbox('Selecionar colaborador', [x['id'] for x in us],format_func=lambda i:next(x['nome']+' ('+x['username']+')' for x in us if x['id']==i))
        target=next(x for x in us if x['id']==uid)
        with st.form('user_edit'):
            newperfil=st.selectbox('Perfil', ['Campo','Escritório','Administrador'],index=['Campo','Escritório','Administrador'].index(target['perfil']))
            active=st.checkbox('Usuário ativo',value=bool(target['ativo']))
            npwd=st.text_input('Nova senha (opcional)',type='password'); upd=st.form_submit_button('Salvar alterações')
        if upd:
            q('UPDATE users SET perfil=:p,ativo=:a WHERE id=:id',{'p':newperfil,'a':int(active),'id':uid})
            if npwd:
                if len(npwd)<8: st.error('A nova senha precisa ter pelo menos 8 caracteres.')
                else:
                    salt,d=hash_pwd(npwd); q('UPDATE users SET salt=:s,senha_hash=:h WHERE id=:id',{'s':salt,'h':d,'id':uid})
            st.success('Cadastro atualizado.'); st.rerun()

st.caption('DDH Web • Primeira versão de trabalho. Configure PostgreSQL antes de disponibilizar às equipes.')
