DDH WEB — PRIMEIRA VERSÃO

O que está incluído:
- Aplicação web Streamlit responsiva para computadores e tablets.
- Primeiro acesso com criação do administrador (sem senha padrão).
- Perfis: Campo, Escritório e Administrador.
- Cadastro de boletins, cabeçalho técnico, materiais e manobras.
- Catálogo original de 55 códigos de atividades do aplicativo desktop.
- Consulta de boletins, indicadores básicos e exportação CSV de manobras.
- Banco SQLite para teste local e suporte a PostgreSQL por DATABASE_URL.

IMPORTANTE
- Esta versão inicia sem importar dados antigos, conforme solicitado.
- SQLite serve apenas para teste local de uma máquina. Para várias equipes acessando ao mesmo tempo pela internet, configure PostgreSQL e hospede a aplicação.
- Antes de colocar em produção, faça teste com dados fictícios, defina backups e revise permissões/fluxo operacional.

TESTE NO WINDOWS
1. Instale Python 3.11 ou superior.
2. Extraia o ZIP em uma pasta.
3. Abra o Prompt de Comando nessa pasta.
4. Execute:
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py
5. Abra o endereço local mostrado no terminal.

PUBLICAÇÃO
Para publicar para as equipes, conecte este projeto a um serviço de hospedagem Streamlit compatível e configure DATABASE_URL com a URL de um PostgreSQL gerenciado. Não use SQLite no deploy multiusuário.

SEGURANÇA
- O primeiro usuário criado será Administrador.
- Use senhas fortes (mínimo 8 caracteres).
- Não compartilhe a URL do banco nem credenciais no código.
