import { useState, useEffect } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { useNotes } from "@/hooks/useNotes";
import { useCollections } from "@/hooks/useCollections";
import { useAuth } from "@/contexts/AuthContext";
import { Button } from "@/components/Button";
import { ArrowLeft, FileText, FolderHeart } from "lucide-react";

const SHARE_STORAGE_KEY = "share_target_pending";

export default function ShareTargetPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const { createNote } = useNotes();
  const { collections, createItem } = useCollections();

  const [title, setTitle] = useState("");
  const [url, setUrl] = useState("");
  const [text, setText] = useState("");
  const [saving, setSaving] = useState(false);
  const [mode, setMode] = useState("note");
  const [selectedCollection, setSelectedCollection] = useState("");

  // Persiste/recupera dados do share para sobreviver a recarregamentos/login
  useEffect(() => {
    const t = searchParams.get("title") || "";
    const u = searchParams.get("url") || "";
    const txt = searchParams.get("text") || "";

    if (t || u || txt) {
      let cleanText = txt;
      if (u && txt.includes(u)) {
        cleanText = txt.replace(u, "").trim();
      }

      const shareData = {
        title: t || u || "Conteúdo compartilhado",
        url: u,
        text: cleanText,
      };

      sessionStorage.setItem(SHARE_STORAGE_KEY, JSON.stringify(shareData));
      setTitle(shareData.title);
      setUrl(shareData.url);
      setText(shareData.text);
    } else {
      const stored = sessionStorage.getItem(SHARE_STORAGE_KEY);
      if (stored) {
        try {
          const data = JSON.parse(stored);
          setTitle(data.title || "");
          setUrl(data.url || "");
          setText(data.text || "");
        } catch {
          sessionStorage.removeItem(SHARE_STORAGE_KEY);
        }
      }
    }
  }, [searchParams]);

  const clearShareData = () => {
    sessionStorage.removeItem(SHARE_STORAGE_KEY);
  };

  const handleSaveNote = async () => {
    setSaving(true);
    try {
      const content = url ? `${url}\n\n${text}` : text;
      await createNote(title, content, null);
      clearShareData();
      navigate("/");
    } catch (e) {
      alert(e.message);
    } finally {
      setSaving(false);
    }
  };

  const handleSaveToCollection = async () => {
    if (!selectedCollection) return;
    setSaving(true);
    try {
      await createItem(selectedCollection, title, url, text);
      clearShareData();
      navigate("/");
    } catch (e) {
      alert(e.message);
    } finally {
      setSaving(false);
    }
  };

  // Se o usuário logar enquanto está nesta página (ex: login em popup),
  // os dados já estão no state via sessionStorage, então nada a fazer.
  // Mas garantimos que collections seja carregado quando user aparecer.

  if (!user) {
    return (
      <div className="min-vh-100 d-flex align-items-center justify-content-center bg-body text-body">
        <div className="text-center d-grid gap-3 content-width-sm px-4">
          <h1 className="fs-3 fw-bold">Knowledge Manager</h1>
          <p className="text-secondary">
            Faça login para salvar o conteúdo compartilhado.
          </p>
          <p className="small text-secondary">
            Os dados foram preservados. Após o login, volte para esta página.
          </p>
          <Button onClick={() => navigate("/")}>
            Ir para Login
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-vh-100 bg-body text-body">
      <div className="content-width-lg mx-auto px-4 py-5 d-grid gap-4">
        <div className="d-flex align-items-center gap-3">
          <Button
            variant="ghost"
            size="icon"
            onClick={() => navigate("/")}
            className="flex-shrink-0"
          >
            <ArrowLeft className="icon-sm" />
          </Button>
          <h1 className="fs-4 fw-bold letter-tight">
            Salvar conteúdo
          </h1>
        </div>

        <div className="d-grid gap-3">
          <div>
            <label className="d-block small fw-medium mb-2">Título</label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="form-control"
            />
          </div>

          {url && (
            <div>
              <label className="d-block small fw-medium mb-2">URL</label>
              <input
                type="text"
                value={url}
                readOnly
                className="form-control"
              />
            </div>
          )}

          {text && (
            <div>
              <label className="d-block small fw-medium mb-2">Texto</label>
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                rows={4}
                className="form-control resize-none"
              />
            </div>
          )}
        </div>

        <div className="d-flex gap-2">
          <button
            onClick={() => setMode("note")}
            className={`btn flex-grow-1 d-flex align-items-center justify-content-center gap-2 ${
              mode === "note" ? "btn-primary" : "btn-outline-secondary"
            }`}
          >
            <FileText className="icon-sm" />
            Nota
          </button>
          <button
            onClick={() => setMode("collection")}
            className={`btn flex-grow-1 d-flex align-items-center justify-content-center gap-2 ${
              mode === "collection" ? "btn-primary" : "btn-outline-secondary"
            }`}
          >
            <FolderHeart className="icon-sm" />
            Coleção
          </button>
        </div>

        {mode === "collection" && (
          <div>
            <label className="d-block small fw-medium mb-2">Coleção</label>
            <select
              value={selectedCollection}
              onChange={(e) => setSelectedCollection(e.target.value)}
              className="form-select"
            >
              <option value="">Selecione uma coleção</option>
              {collections.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>
        )}

        <Button
          onClick={mode === "note" ? handleSaveNote : handleSaveToCollection}
          disabled={saving || (mode === "collection" && !selectedCollection)}
          className="w-100"
        >
          {saving ? "Salvando..." : "Salvar"}
        </Button>
      </div>
    </div>
  );
}