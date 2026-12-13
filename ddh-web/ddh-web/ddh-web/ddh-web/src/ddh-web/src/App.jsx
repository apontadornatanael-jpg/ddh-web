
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
  {
    nome: "Dashboard",
    icone: LayoutDashboard,
    perfis: ["administrador", "escritorio", "campo"]
  },
  {
    nome: "Boletins",
    icone: ClipboardList,
    perfis: ["administrador", "escritorio", "campo"]
  },
  {
    nome: "Equipes",
    icone: Users,
    perfis: ["administrador", "escritorio"]
  },
  {
    nome: "Sondas",
    icone: Drill,
    perfis: ["administrador", "escritorio"]
  },
  {
    nome: "Projetos",
    icone: FolderKanban,
    perfis: ["administrador", "escritorio"]
  },
  {
    nome: "Materiais",
    icone: Package,
    perfis: ["administrador", "escritorio"]
  },
  {
    nome: "Relatórios",
    icone: FileBarChart,
    perfis: ["administrador", "escritorio"]
  },
  {
    nome: "Configurações",
    icone: Settings,
    perfis: ["administrador"]
  }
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
    let requisicao = 0;

    async function carregarPerfil(user) {
      const atual = ++requisicao;

      if (!user) {
        if (ativo && atual === requisicao) {
          setUsuario(null);
          setPerfil(null);
          setCarregando(false);
        }
        return;
      }

      setCarregando(true);
      setErro("");

      const { data, error } = await supabase
        .from("perfis_usuarios")
        .select("id, nome, cargo, perfil, ativo")
        .eq("id", user.id)
        .maybeSingle();

      if (!ativo || atual !== requisicao) return;

      if (error) {
        setErro("Não foi possível consultar seu perfil. Tente novamente.");
        setUsuario(null);
        setPerfil(null);
        setCarregando(false);
        return;
      }

      if (!data || !data.ativo) {
        setUsuario(null);
        setPerfil(null);
        setErro("Usuário sem perfil ativo. Procure o administrador.");
        setCarregando(false);

        await supabase.auth.signOut();
        return;
      }

      setUsuario(user);
      setPerfil(data);
      setPagina("Dashboard");
      setCarregando(false);
    }

    async function iniciar() {
      const { data, error } = await supabase.auth.getSession();

      if (!ativo) return;

      if (error) {
        setErro("Erro ao verificar a sessão.");
        setCarregando(false);
        return;
      }

      await carregarPerfil(data.session?.user ?? null);
    }

    iniciar();

    const { data: listener } =
      supabase.auth.onAuthStateChange((_event, session) => {
        setTimeout(() => {
          if (ativo) {
            carregarPerfil(session?.user ?? null);
          }
        }, 0);
      });

    return () => {
      ativo = false;
      listener.subscription.unsubscribe();
    };
  }, []);

  async function sair() {
    setErro("");

    const { error } = await supabase.auth.signOut();

    if (error) {
      setErro("Não foi possível encerrar a sessão.");
      return;
    }

    setUsuario(null);
    setPerfil(null);
    setPagina("Dashboard");
  }

  if (carregando) {
    return (
      <div className="carregando">
        <Activity size={30} />
        <p>Carregando DDH...</p>
      </div>
    );
  }

  if (!usuario || !perfil) {
    return (
      <>
        <Login />
        {erro && <div className="erro-global">{erro}</div>}
      </>
    );
  }

  const menuPermitido = menu.filter((item) =>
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
              <small>{perfil.cargo || perfil.perfil}</small>
            </div>
          )}
        </div>
      </aside>

      <main className="conteudo">
        <header>
          <button
            className="botao-menu"
            onClick={() => setMenuAberto(!menuAberto)}
            aria-label="Abrir ou fechar menu"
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
              <p>
                Bem-vindo, {perfil.nome}.
              </p>
            </div>
          </div>

          {pagina === "Dashboard" && (
            <div className="indicadores">
              <article>
                <span>Boletins registrados</span>
                <strong>—</strong>
                <small>Aguardando integração</small>
              </article>

              <article>
                <span>Equipes cadastradas</span>
                <strong>—</strong>
                <small>Aguardando integração</small>
              </article>

              <article>
                <span>Sondas cadastradas</span>
                <strong>—</strong>
                <small>Aguardando integração</small>
              </article>

              <article>
                <span>Projetos cadastrados</span>
                <strong>—</strong>
                <small>Aguardando integração</small>
              </article>
            </div>
          )}

          <div className="painel">
            <h2>{pagina}</h2>

            <p>
              Módulo preparado para integração com o banco de dados
              Supabase.
            </p>

            <p>
              Usuário: <strong>{usuario.email}</strong>
            </p>

            <p>
              Perfil: <strong>{perfil.perfil}</strong>
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}
