
import { useState } from "react";
import {
  LayoutDashboard,
  ClipboardList,
  Users,
  Drill,
  FolderKanban,
  Package,
  FileBarChart,
  Settings,
  LogOut,
  Menu,
  Activity
} from "lucide-react";

const menu = [
  { nome: "Dashboard", icone: LayoutDashboard },
  { nome: "Boletins", icone: ClipboardList },
  { nome: "Equipes", icone: Users },
  { nome: "Sondas", icone: Drill },
  { nome: "Projetos", icone: FolderKanban },
  { nome: "Materiais", icone: Package },
  { nome: "Relatórios", icone: FileBarChart },
  { nome: "Configurações", icone: Settings }
];

export default function App() {
  const [pagina, setPagina] = useState("Dashboard");
  const [menuAberto, setMenuAberto] = useState(true);

  return (
    <div className="app">
      <aside className={`sidebar ${menuAberto ? "" : "fechado"}`}>
        <div className="logo">
          <Activity size={27} />
          {menuAberto && <span>DDH</span>}
        </div>

        <nav>
          {menu.map(({ nome, icone: Icon }) => (
            <button
              key={nome}
              className={pagina === nome ? "ativo" : ""}
              onClick={() => setPagina(nome)}
              title={nome}
            >
              <Icon size={20} />
              {menuAberto && <span>{nome}</span>}
            </button>
          ))}
        </nav>

        <div className="usuario">
          <div className="avatar">A</div>
          {menuAberto && (
            <div>
              <strong>Administrador</strong>
              <small>Gestão do sistema</small>
            </div>
          )}
        </div>
      </aside>

      <main className="conteudo">
        <header>
          <button
            className="botao-menu"
            onClick={() => setMenuAberto(!menuAberto)}
          >
            <Menu size={22} />
          </button>
          <div>
            <strong>DDH | Gestão de Sondagem</strong>
            <small> Sistema de controle operacional</small>
          </div>
          <button className="sair">
            <LogOut size={18} />
            Sair
          </button>
        </header>

        <section className="pagina">
          <div className="titulo">
            <div>
              <h1>{pagina}</h1>
              <p>Bem-vindo ao sistema de gestão DDH.</p>
            </div>
          </div>

          <div className="indicadores">
            <article>
              <span>Boletins registrados</span>
              <strong>0</strong>
              <small>Total de registros</small>
            </article>
            <article>
              <span>Equipes cadastradas</span>
              <strong>0</strong>
              <small>Equipes operacionais</small>
            </article>
            <article>
              <span>Sondas cadastradas</span>
              <strong>0</strong>
              <small>Equipamentos ativos</small>
            </article>
            <article>
              <span>Projetos cadastrados</span>
              <strong>0</strong>
              <small>Projetos em gestão</small>
            </article>
          </div>

          <div className="painel">
            <h2>{pagina}</h2>
            <p>
              A estrutura inicial do DDH está sendo preparada.
              Os módulos serão conectados ao banco de dados Supabase.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}
