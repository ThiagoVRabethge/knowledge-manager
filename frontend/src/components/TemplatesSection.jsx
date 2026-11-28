import { useTemplates } from "@/hooks/useTemplates";
import { FileText, Plus, Trash2 } from "lucide-react";
import { useState } from "react";
import { Button } from "./Button";
import { TemplateEditor } from "./TemplateEditor";

export function TemplatesSection() {
  const { templates, createTemplate, deleteTemplate } = useTemplates();

  const [isCreating, setIsCreating] = useState(false);

  const [editingTemplate, setEditingTemplate] = useState(null);

  const [formName, setFormName] = useState("");

  const [actionError, setActionError] = useState("");

  const openCreateDialog = () => {
    setIsCreating(true);

    setFormName("");
    setActionError("");
  };

  const handleCreateSubmit = async () => {
    if (!formName.trim()) return;

    try {
      await createTemplate(formName, "");
      setIsCreating(false);
      setActionError("");
    } catch (error) {
      setActionError(error.message || "Não foi possível criar o template.");
    }
  };

  const handleDelete = async (id) => {
    try {
      await deleteTemplate(id);
      setActionError("");
    } catch (error) {
      setActionError(error.message || "Não foi possível excluir o template.");
    }
  };

  if (editingTemplate) {
    return (
      <TemplateEditor
        template={editingTemplate}
        onBack={() => setEditingTemplate(null)}
      />
    );
  }

  return (
    <div className="mb-3">
      <div className="d-flex align-items-center justify-content-between px-2 mb-2">
        <p className="tiny-text fw-semibold text-secondary text-uppercase letter-wide">
          Templates
        </p>

        <button
          onClick={openCreateDialog}
          className="p-1 rounded hover-surface"
          title="Novo template"
        >
          <Plus className="icon-xs text-secondary" />
        </button>
      </div>

      {actionError && (
        <p className="small text-danger px-2" role="alert">
          {actionError}
        </p>
      )}

      <div className="d-grid gap-1">
        {
          templates.length === 0 && (
            <p className="small text-secondary px-2 py-2">
              Nenhum template criado.
            </p>
          )
        }

        {
          templates.map((template) => (
            <div key={template.id} className="reveal-parent d-flex align-items-center">
              <button
                onClick={() => setEditingTemplate(template)}
                className="d-flex align-items-center gap-2 flex-grow-1 py-1 px-2 rounded-2 small text-secondary hover-surface hover-text-body transition-fast"
              >
                <FileText className="icon-xs flex-shrink-0" />

                <span className="text-truncate">{template.name}</span>
              </button>

              <button
                onClick={() => handleDelete(template.id)}
                className="delete-action"
                title="Excluir template"
                aria-label={`Excluir template ${template.name}`}
              >
                <Trash2 className="icon-xs" />
              </button>
            </div>
          ))
        }
      </div>

      {
        isCreating && (
          <div className="position-fixed top-0 start-0 end-0 bottom-0 z-layer d-flex align-items-center justify-content-center overlay-scrim p-4">
            <div className="surface border rounded-3 shadow w-100 content-width-sm p-4 d-grid gap-3">
              <h3 className="small fw-semibold">Novo template</h3>

              <input
                placeholder="Nome do template"
                value={formName}
                onChange={(e) => setFormName(e.target.value)}
                className="w-100 control-height-md rounded-2 border border-secondary-subtle bg-body px-3 small"
                autoFocus
              />

              <div className="d-flex justify-content-end gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setIsCreating(false)}
                >
                  Cancelar
                </Button>

                <Button
                  size="sm"
                  onClick={handleCreateSubmit}
                >
                  Criar
                </Button>
              </div>
            </div>
          </div>
        )
      }
    </div>
  );
}
