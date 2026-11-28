import { Button } from "./Button";
import { Modal } from "./Modal";
import { API_URL } from "@/config/apiUrl";
import { Sparkles } from "lucide-react";
import { useState } from "react";

export function AIGenerateDialog({ context, onInsert }) {
  const [open, setOpen] = useState(false);
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState("");

  const handleGenerate = async () => {
    if (!prompt.trim()) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/ai/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ prompt, context }),
      });
      if (!res.ok) throw new Error("Falha na geração");
      const data = await res.json();
      setResult(data.text);
    } catch (e) {
      setResult("Erro ao gerar texto. Verifique se a chave Gemini está configurada no backend.");
    } finally {
      setLoading(false);
    }
  };

  const handleInsert = () => {
    onInsert(result);
    setOpen(false);
    setPrompt("");
    setResult("");
  };

  return (
    <Modal
      open={open}
      onClose={setOpen}
      title="Gerar com IA"
      description="Descreva o que você quer que a IA escreva para esta nota."
      trigger={
        <Button variant="ghost" size="sm" className="gap-2" onClick={() => setOpen(true)}>
          <Sparkles className="icon-xs" />
          <span className="d-none d-sm-inline">IA</span>
        </Button>
      }
    >
      <div className="d-grid gap-3">
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Ex: Escreva um resumo sobre..."
            className="form-control"
            rows={4}
          />
          <Button onClick={handleGenerate} disabled={loading || !prompt.trim()}>
            {loading ? "Gerando..." : "Gerar"}
          </Button>
          {result && (
            <div className="border rounded p-3 bg-body-secondary overflow-y-auto modal-result">
              <pre className="small text-break font-monospace mb-0">{result}</pre>
            </div>
          )}
      </div>
      <div className="d-flex justify-content-end gap-2 mt-2">
          <Button variant="outline" onClick={() => setOpen(false)}>Cancelar</Button>
          <Button onClick={handleInsert} disabled={!result}>Inserir na nota</Button>
      </div>
    </Modal>
  );
}