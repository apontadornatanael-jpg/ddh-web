
import { useEffect, useState } from "react";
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

import Login from "./Login";
import { supabase } from "./supabase";

const menu = [
  { nome: "Dashboard", icone: LayoutDashboard, perfis: ["administrador", "escritorio", "campo"] },
  { nome: "Boletins", icone: ClipboardList, perfis: ["administrador", "escritorio", "campo"] },
  { nome: "Equipes", icone: Users, perfis: ["administrador", "escritorio"] },
  { nome: "Sondas", icone: Drill, perfis: ["administrador", "escritorio"] },
  { nome: "Projetos", icone: FolderKanban, perfis: ["administrador", "escritorio"] },
  { nome: "Materiais", icone: Package, perfis: ["administrador", "escritorio"] },
  { nome: "Relatórios", icone: FileBarChart, perfis: ["administrador", "escritorio"] },
  { nome: "Configurações", icone: Settings, perfis: ["administrador"] }
];

export default function App() {
  const [usuario, setUsuario] = useState(null);
  const [perfil, setPerfil] = useState(null);
  const [pagina, setPagina] = useState("Dashboard");
  const [menuAberto, setMenuAberto] = useState(true);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState("");

  useEffect(() => {
    let ativo = true;

    async function carregarPerfil(user) {
      if (!user) {
        if (ativo) {
          setUsuario(null);
          setPerfil(null);
          setCarregando(false);
        }
        return;
      }

      const { data, error } = await supabase
        .from("perfis_usuarios")
        .select("id, nome, cargo, perfil, ativo")
        .eq("id", user.id)
        .maybeSingle();

      if (!ativo) return;

      if (error || !data || !data.ativo) {
        await supabase.auth.signOut();
        setUsuario(null);
        setPerfil(null);
        setErro("Usuário sem perfil ativo. Procure o administrador.");
        setCarregando(false);
        return;
      }

      setUsuario(user);
      setPerfil(data);
      setErro("");
      setCarregando(false);
    }

    supabase.auth.getSession().then(({ data }) => {
      carregarPerfil(data.session?.user ?? null);
    });

    const { data: listener } = supabase.auth.onAuthStateChange(
      (_event, session) => {
        carregarPerfil(session?.user ?? null);
      }
    );

    return () => {
      ativo = false;
      listener.subscription.unsubscribe();
    };
  }, []);

  async function sair() {
    await supabase.auth.signOut();
    setUsuario(null);
    setPerfil(null);
    setPagina("Dashboard");
  }

  if (carregando) {
    return <div className="carregando">Carregando DDH...</div>;
  }

  if (!usuario || !perfil) {
    return (
      <>
        <Login onLogin={() => {}} />
        {erro && <p className="erro-global">{erro}</p>}
      </>
    );
  }

  const menuPermitido = menu.filter(item =>
    item.perfis.includes(perfil.perfil)
  );

  return (
    <div className="app">
      <aside className={`sidebar ${menuAberto ? "" : "fechado"}`}>
        <div className="logo">
          <Activity size={27} />
          {menuAberto && <span>DDH</span>}
        </div>

        <nav>
          {menuPermitido.map(({ nome, icone: Icon }) => (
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
          <div className="avatar">
            {(perfil.nome || "U").charAt(0).toUpperCase()}
          </div>
          {menuAberto && (
            <div>
              <strong>{perfil.nome}</strong>
              <small>{perfil.perfil}</small>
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
            <small>Sistema de controle operacional</small>
          </div>

          <button className="sair" onClick={sair}>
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

          {pagina === "Dashboard" && (
            <div className="indicadores">
              <article>
                <span>Boletins registrados</span>
                <strong>—</strong>
                <small>Dados do Supabase serão integrados</small>
              </article>
              <article>
                <span>Equipes cadastradas</span>
                <strong>—</strong>
                <small>Dados do Supabase serão integrados</small>
              </article>
              <article>
                <span>Sondas cadastradas</span>
                <strong>—</strong>
                <small>Dados do Supabase serão integrados</small>
              </article>
              <article>
                <span>Projetos cadastrados</span>
                <strong>—</strong>
                <small>Dados do Supabase serão integrados</small>
              </article>
            </div>
          )}

          <div className="painel">
            <h2>{pagina}</h2>
            <p>
              Perfil conectado: <strong>{perfil.perfil}</strong>.
              A estrutura de acesso está preparada.
              Os módulos operacionais serão integrados em seguida.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}
