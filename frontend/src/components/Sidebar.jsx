import { useCallback, useEffect, useState } from "react";
import {
  Bookmark,
  FilePlus2,
  FolderPlus,
  Plus,
  Search,
  Trash2,
  X,
} from "lucide-react";
import { cn } from "@/lib/cn";
import { CreateBoxDialog } from "./CreateBoxDialog";
import { CreateCollectionDialog } from "./CreateCollectionDialog";
import { CreateFolderDialog } from "./CreateFolderDialog";
import { CreateNoteDialog } from "./CreateNoteDialog";
import { ExportButton } from "./ExportButton";
import { FolderTreeNode } from "./FolderTree";
import { TemplatesSection } from "./TemplatesSection";

export function Sidebar({
  tree,
  notes,
  collections,
  boxes,
  activeBox,
  onSelectBox,
  onCreateBox,
  selectedNoteId,
  selectedCollectionId,
  expandedIds,
  onToggleExpand,
  onSelectNote,
  onSelectCollection,
  onCreateFolder,
  onCreateNote,
  onCreateCollection,
  onDeleteFolder,
  onDeleteNote,
  onDeleteCollection,
  onSearch,
  mobileOpen,
  onMobileClose,
}) {
  const [search, setSearch] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState("");

  useEffect(() => {
    if (search.trim().length < 2) {
      setSearchResults([]);
      setSearchError("");
      return undefined;
    }

    let active = true;
    setSearchError("");
    const timer = setTimeout(async () => {
      setSearching(true);
      try {
        const results = await onSearch(search.trim());
        if (active) setSearchResults(results);
      } catch (error) {
        if (active) {
          setSearchResults([]);
          setSearchError(error.message || "Falha ao buscar notas.");
        }
      } finally {
        if (active) setSearching(false);
      }
    }, 250);

    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [search, onSearch]);

  const selectNote = useCallback((noteId) => {
    onSelectNote(noteId);
    onMobileClose();
  }, [onSelectNote, onMobileClose]);

  const selectCollection = useCallback((collectionId) => {
    onSelectCollection(collectionId);
    onMobileClose();
  }, [onSelectCollection, onMobileClose]);

  const unfiledNotes = notes.filter((note) => !note.folder_id);
  const showingSearch = search.trim().length >= 2;

  const content = (
    <aside className="app-sidebar">
      <header className="sidebar-brand">
        <img className="sidebar-brand-mark" src="/icon-192.png" alt="" />
        <div className="min-width-0">
          <strong>Sapien</strong>
          <span>Seu espaço de notas</span>
        </div>
        <button
          type="button"
          className="icon-button sidebar-close d-lg-none"
          aria-label="Fechar navegação"
          onClick={onMobileClose}
        >
          <X size={18} />
        </button>
      </header>

      <div className="sidebar-box-switcher">
        <label className="visually-hidden" htmlFor="active-box-select">Box atual</label>
        <select
          id="active-box-select"
          className="form-select form-select-sm"
          value={activeBox?.id || ""}
          onChange={(event) => {
            const box = boxes.find((item) => item.id === event.target.value);
            if (box) onSelectBox(box);
          }}
          aria-label="Box atual"
        >
          {boxes.map((box) => (
            <option key={box.id} value={box.id}>{box.name}</option>
          ))}
        </select>
        <CreateBoxDialog
          onCreate={onCreateBox}
          trigger={
            <button
              type="button"
              className="icon-button"
              aria-label="Criar nova box"
              title="Criar nova box"
            >
              <Plus size={17} />
            </button>
          }
        />
      </div>

      <div className="sidebar-create-actions">
        <CreateNoteDialog
          onCreate={onCreateNote}
          trigger={
            <button type="button" className="create-note-button">
              <FilePlus2 size={17} />
              <span>Nova nota</span>
            </button>
          }
        />
        <div className="d-flex gap-2">
          <CreateFolderDialog
            onCreate={onCreateFolder}
            trigger={
              <button type="button" className="sidebar-secondary-action">
                <FolderPlus size={16} />
                <span>Nova pasta</span>
              </button>
            }
          />
          <CreateCollectionDialog
            onCreate={onCreateCollection}
            trigger={
              <button type="button" className="sidebar-secondary-action">
                <Bookmark size={15} />
                <span>Coleção</span>
              </button>
            }
          />
        </div>
      </div>

      <label className="sidebar-search">
        <Search size={16} aria-hidden="true" />
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Buscar notas"
          aria-label="Buscar notas"
        />
        {searching && <span className="search-spinner" aria-label="Buscando" />}
      </label>

      <div className="sidebar-scroll">
        {showingSearch ? (
          <section className="sidebar-section">
            <div className="sidebar-section-heading">Resultados</div>
            {searchResults.map((note) => (
              <div className="sidebar-note-row" key={note.id}>
                <button
                  type="button"
                  className={cn(
                    "sidebar-item sidebar-note-item",
                    selectedNoteId === note.id && "is-selected"
                  )}
                  onClick={() => selectNote(note.id)}
                >
                  <span className="sidebar-item-dot" />
                  <span className="sidebar-item-label">{note.title}</span>
                </button>
                <button
                  type="button"
                  className="icon-button sidebar-delete"
                  aria-label={`Excluir nota ${note.title}`}
                  title="Excluir nota"
                  onClick={() => onDeleteNote(note.id)}
                >
                  <Trash2 size={15} />
                </button>
              </div>
            ))}
            {!searching && searchResults.length === 0 && (
              <p className="sidebar-empty">
                {searchError || "Nenhuma nota encontrada."}
              </p>
            )}
          </section>
        ) : (
          <>
            <section className="sidebar-section">
              <div className="sidebar-section-title">
                <span>Pastas</span>
                <CreateFolderDialog
                  onCreate={onCreateFolder}
                  trigger={
                    <button
                      type="button"
                      className="icon-button sidebar-section-add"
                      title="Criar pasta"
                      aria-label="Criar pasta"
                    >
                      <Plus size={16} />
                    </button>
                  }
                />
              </div>
              {tree.map((node) => (
                <FolderTreeNode
                  key={node.id}
                  node={node}
                  selectedNoteId={selectedNoteId}
                  expandedIds={expandedIds}
                  onToggleExpand={onToggleExpand}
                  onSelectNote={selectNote}
                  onCreateFolder={onCreateFolder}
                  onCreateNote={onCreateNote}
                  onDeleteFolder={onDeleteFolder}
                  onDeleteNote={onDeleteNote}
                />
              ))}
              {tree.length === 0 && (
                <p className="sidebar-empty">Crie uma pasta para organizar suas notas.</p>
              )}
            </section>

            <section className="sidebar-section">
              <div className="sidebar-section-title">
                <span>Sem pasta</span>
                <span className="sidebar-count">{unfiledNotes.length}</span>
              </div>
              {unfiledNotes.map((note) => (
                <div className="sidebar-note-row" key={note.id}>
                  <button
                    type="button"
                    className={cn(
                      "sidebar-item sidebar-note-item",
                      selectedNoteId === note.id && "is-selected"
                    )}
                    onClick={() => selectNote(note.id)}
                  >
                    <span className="sidebar-item-dot" />
                    <span className="sidebar-item-label">{note.title}</span>
                  </button>
                  <button
                    type="button"
                    className="icon-button sidebar-delete"
                    aria-label={`Excluir nota ${note.title}`}
                    title="Excluir nota"
                    onClick={() => onDeleteNote(note.id)}
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              ))}
              {unfiledNotes.length === 0 && (
                <p className="sidebar-empty">Suas notas sem pasta aparecerão aqui.</p>
              )}
            </section>

            {collections.length > 0 && (
              <section className="sidebar-section">
                <div className="sidebar-section-title">Coleções</div>
                {collections.map((collection) => (
                  <div className="sidebar-note-row" key={collection.id}>
                    <button
                      type="button"
                      className={cn(
                        "sidebar-item",
                        selectedCollectionId === collection.id && "is-selected"
                      )}
                      onClick={() => selectCollection(collection.id)}
                    >
                      <Bookmark size={15} />
                      <span className="sidebar-item-label">{collection.name}</span>
                    </button>
                    <button
                      type="button"
                      className="icon-button sidebar-delete"
                      aria-label={`Excluir coleção ${collection.name}`}
                      title="Excluir coleção"
                      onClick={() => onDeleteCollection(collection.id)}
                    >
                      <Trash2 size={15} />
                    </button>
                  </div>
                ))}
              </section>
            )}

            <TemplatesSection />
          </>
        )}
      </div>

      <footer className="sidebar-footer">
        <ExportButton />
        <span className="sidebar-footer-caption">Somente você tem acesso</span>
      </footer>
    </aside>
  );

  return (
    <>
      <div className="d-none d-lg-flex h-100">{content}</div>
      {mobileOpen && (
        <div className="sidebar-backdrop d-lg-none" onClick={onMobileClose}>
          <div onClick={(event) => event.stopPropagation()}>{content}</div>
        </div>
      )}
    </>
  );
}
