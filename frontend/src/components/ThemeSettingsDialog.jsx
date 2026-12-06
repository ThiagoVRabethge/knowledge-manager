import { useEffect, useState } from "react";
import { Palette } from "lucide-react";
import { DEFAULT_THEME } from "@/lib/theme";
import { Modal } from "./Modal";

const FONT_OPTIONS = [
  { value: "system", label: "Sistema" },
  { value: "sans", label: "Sem serifa" },
  { value: "serif", label: "Serifa" },
  { value: "mono", label: "Monoespaçada" },
];

const COLOR_OPTIONS = [
  { name: "Cor de destaque", key: "accent_color" },
  { name: "Fundo", key: "background_color" },
  { name: "Superfícies", key: "surface_color" },
  { name: "Texto", key: "text_color" },
];

export function ThemeSettingsDialog({ theme, onSave }) {
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ ...DEFAULT_THEME, ...(theme || {}) });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!open) setForm({ ...DEFAULT_THEME, ...(theme || {}) });
  }, [open, theme]);

  const update = (key, value) => {
    setForm((current) => ({ ...current, [key]: value }));
    setError("");
  };

  const save = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSave(form);
      setOpen(false);
    } catch (saveError) {
      setError(saveError.message || "Não foi possível salvar o tema.");
    } finally {
      setSaving(false);
    }
  };

  const restoreOriginal = async () => {
    setSaving(true);
    setError("");
    try {
      await onSave({ ...DEFAULT_THEME });
      setForm({ ...DEFAULT_THEME });
      setOpen(false);
    } catch (saveError) {
      setError(saveError.message || "Não foi possível restaurar o tema original.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={setOpen}
      title="Personalizar tema"
      description="Escolha uma fonte e ajuste as cores do seu espaço."
      size="modal-dialog-narrow"
      trigger={
        <button
          type="button"
          className="sidebar-theme-button"
          aria-label="Personalizar tema"
          title="Personalizar tema"
        >
          <Palette size={16} />
          <span>Tema</span>
        </button>
      }
    >
      <form onSubmit={save} className="theme-settings-form">
        <label className="form-label" htmlFor="theme-name">
          Nome do tema
        </label>
        <input
          id="theme-name"
          className="form-control mb-3"
          maxLength={40}
          value={form.name}
          onChange={(event) => update("name", event.target.value)}
          required
        />

        <label className="form-label" htmlFor="theme-font">
          Fonte
        </label>
        <select
          id="theme-font"
          className="form-select mb-3"
          value={form.font_family}
          onChange={(event) => update("font_family", event.target.value)}
        >
          {FONT_OPTIONS.map((font) => (
            <option key={font.value} value={font.value}>
              {font.label}
            </option>
          ))}
        </select>

        <div className="theme-color-list">
          {COLOR_OPTIONS.map(({ name, key }) => (
            <label key={key} className="theme-color-control">
              <span>{name}</span>
              <input
                type="color"
                className="form-control form-control-color"
                value={form[key]}
                onChange={(event) => update(key, event.target.value)}
                aria-label={name}
              />
            </label>
          ))}
        </div>

        <div className="theme-preview" aria-live="polite">
          <span
            className="theme-preview-swatch"
            style={{ backgroundColor: form.accent_color }}
          />
          <span>{form.name || "Prévia do tema"}</span>
          <span className="theme-preview-font">{form.font_family}</span>
        </div>

        {error && <p className="text-danger small mt-3 mb-0" role="alert">{error}</p>}
        <div className="d-flex flex-wrap justify-content-between gap-2 mt-4">
          <button
            type="button"
            className="btn btn-outline-secondary"
            onClick={restoreOriginal}
            disabled={saving}
          >
            Voltar ao tema original
          </button>
          <div className="d-flex gap-2 ms-auto">
            <button
              type="button"
              className="btn btn-outline-secondary"
              onClick={() => setOpen(false)}
              disabled={saving}
            >
              Cancelar
            </button>
            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? "Salvando..." : "Salvar tema"}
            </button>
          </div>
        </div>
      </form>
    </Modal>
  );
}
