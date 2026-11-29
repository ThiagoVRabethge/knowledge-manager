import { useRef, useState } from "react";
import {
  AlignCenter,
  AlignLeft,
  AlignRight,
  Image,
  Loader2,
  Trash2,
  Upload,
} from "lucide-react";
import { Button } from "./Button";

const alignmentOptions = [
  { value: "left", label: "Esquerda", Icon: AlignLeft },
  { value: "center", label: "Centro", Icon: AlignCenter },
  { value: "right", label: "Direita", Icon: AlignRight },
];

const validImageTypes = new Set([
  "image/jpeg",
  "image/png",
  "image/gif",
  "image/webp",
  "image/svg+xml",
]);
const maxImageSize = 10 * 1024 * 1024;

export function ImageUploader({
  noteId,
  onUpload,
  onImageDelete,
  images = [],
  disabled = false,
  onImageInsert,
  onImagesChange,
  alignment,
  onAlignmentChange,
}) {
  const [open, setOpen] = useState(false);
  const [uploading, setUploading] = useState(false);
  const fileInputRef = useRef(null);

  const handleFileSelect = async (event) => {
    const files = Array.from(event.currentTarget.files || []);
    event.currentTarget.value = "";

    const validFiles = files.filter((file) => {
      if (!validImageTypes.has(file.type)) {
        alert(`Arquivo "${file.name}" não é um tipo de imagem válido.`);
        return false;
      }

      if (file.size > maxImageSize) {
        alert(`Arquivo "${file.name}" é muito grande. O limite é 10 MB.`);
        return false;
      }

      return true;
    });

    if (validFiles.length === 0) return;

    setUploading(true);
    let uploadedAny = false;
    try {
      for (const file of validFiles) {
        try {
          const image = await onUpload(noteId, file);
          if (image) {
            onImageInsert?.(image, alignment);
            uploadedAny = true;
          }
        } catch (error) {
          alert(`Falha ao enviar ${file.name}: ${error.message}`);
        }
      }
    } finally {
      setUploading(false);
    }

    if (uploadedAny && onImagesChange) {
      try {
        await onImagesChange();
      } catch (error) {
        alert(`Imagem enviada, mas não foi possível atualizar a lista: ${error.message}`);
      }
    }
  };

  const handleDeleteImage = async (image) => {
    if (!window.confirm(`Excluir a imagem "${image.original_filename}"?`)) return;

    try {
      await onImageDelete(image.id);
    } catch (error) {
      alert(`Falha ao excluir imagem: ${error.message}`);
      return;
    }

    if (onImagesChange) {
      try {
        await onImagesChange();
      } catch (error) {
        alert(`Imagem excluída, mas não foi possível atualizar a lista: ${error.message}`);
      }
    }
  };

  const handleInsertExistingImage = (image) => {
    onImageInsert?.(image, alignment);
    setOpen(false);
  };

  return (
    <div className="position-relative">
      <Button
        variant="ghost"
        size="icon"
        className="control-height-sm control-width-sm"
        title="Adicionar ou inserir imagem"
        aria-label="Adicionar ou inserir imagem"
        aria-expanded={open}
        onClick={() => setOpen((current) => !current)}
        disabled={disabled}
      >
        <Image className="icon-xs" />
      </Button>

      {open && (
        <>
          <div
            className="position-fixed top-0 start-0 end-0 bottom-0 z-content"
            onClick={() => setOpen(false)}
          />
          <div
            className="position-absolute end-0 inset-top-full mt-1 rounded-2 border surface shadow z-dropdown p-3"
            style={{ width: 280 }}
          >
            <p className="small fw-medium mb-2">Alinhamento da imagem</p>
            <div className="d-flex gap-1 mb-3" role="group" aria-label="Alinhamento da imagem">
              {alignmentOptions.map(({ value, label, Icon }) => (
                <Button
                  key={value}
                  variant={alignment === value ? "secondary" : "ghost"}
                  size="sm"
                  className="flex-grow-1"
                  aria-pressed={alignment === value}
                  onClick={() => onAlignmentChange(value)}
                >
                  <Icon className="icon-xs me-1" />
                  {label}
                </Button>
              ))}
            </div>

            <input
              ref={fileInputRef}
              type="file"
              accept="image/jpeg,image/png,image/gif,image/webp,image/svg+xml"
              multiple
              onChange={handleFileSelect}
              hidden
              disabled={disabled || uploading}
            />
            <Button
              variant="secondary"
              size="sm"
              className="w-100"
              onClick={() => fileInputRef.current?.click()}
              disabled={disabled || uploading}
            >
              {uploading ? (
                <>
                  <Loader2 className="me-1 animate-spin" size={14} />
                  Enviando...
                </>
              ) : (
                <>
                  <Upload className="me-1" size={14} />
                  Escolher imagem
                </>
              )}
            </Button>

            {images.length > 0 && (
              <div className="mt-3">
                <p className="small fw-medium mb-1">Imagens desta nota</p>
                <div className="d-grid gap-1">
                  {images.map((image) => (
                    <div key={image.id} className="d-flex align-items-center gap-1">
                      <button
                        type="button"
                        className="btn btn-link text-body text-start text-truncate flex-grow-1 p-1 small"
                        title={`Inserir ${image.original_filename}`}
                        onClick={() => handleInsertExistingImage(image)}
                      >
                        {image.original_filename}
                      </button>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="square-control-sm"
                        title={`Excluir ${image.original_filename}`}
                        aria-label={`Excluir ${image.original_filename}`}
                        onClick={() => handleDeleteImage(image)}
                      >
                        <Trash2 className="icon-xs text-danger" />
                      </Button>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
