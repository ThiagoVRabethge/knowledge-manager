import { Button } from "@/components/Button";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { Download } from "lucide-react";

export function ExportButton() {
  const handleExport = async () => {
    const res = await authFetch(`${API_URL}/export/markdown`);

    const blob = await res.blob();

    const url = window.URL.createObjectURL(blob);

    const a = document.createElement("a");

    a.href = url;

    a.download = "sapien-backup.zip";

    document.body.appendChild(a);

    a.click();

    a.remove();

    window.URL.revokeObjectURL(url);
  };

  return (
    <Button variant="ghost" size="icon" onClick={handleExport} className="square-control" title="Exportar backup">
      <Download className="icon-sm" />

      <span className="visually-hidden">Exportar</span>
    </Button>
  );
}
