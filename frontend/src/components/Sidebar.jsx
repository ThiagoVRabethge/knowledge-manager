import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Bookmark,
  FilePlus2,
  FolderPlus,
  MessageSquareText,
  MoveRight,
  Plus,
  Search,
  Settings2,
  Trash2,
  X,
} from "lucide-react";
import { cn } from "@/lib/cn";
import { sortFolderTree, sortItems } from "@/lib/sortItems";
import { CreateWorkspaceDialog } from "./CreateWorkspaceDialog";
import { CreateCollectionDialog } from "./CreateCollectionDialog";
import { CreateFolderDialog } from "./CreateFolderDialog";
import { CreateNoteDialog } from "./CreateNoteDialog";
import { ExportButton } from "./ExportButton";
import { FolderTreeNode } from "./FolderTree";
import { MoveItemDialog } from "./MoveItemDialog";
import { ManageWorkspaceDialog } from "./ManageWorkspaceDialog";
import { ThemeSettingsDialog } from "./ThemeSettingsDialog";
import { TemplatesSection } from "./TemplatesSection";

export function Sidebar({
  tree,
  notes,
  collections,
  workspaces,
  activeWorkspace,
  sortOrder,
  onSortOrderChange,
  onSelectWorkspace,
  onCreateWorkspace,
  onRenameWorkspace,
  onDeleteWorkspace,
  selectedNoteId,
  selectedCollectionId,
  chats,
  selectedChatId,
  expandedIds,
  onToggleExpand,
  onSelectNote,
  onSelectCollection,
  onSelectChat,
  onCreateChat,
  onDeleteChat,
  onCreateFolder,
  onCreateNote,
  onCreateCollection,
  onDeleteFolder,
  onDeleteNote,
  onMoveFolder,
  onMoveNote,
  onDeleteCollection,
  onSearch,
  theme,
  onSaveTheme,
  mobileOpen,
  onMobileClose,
}) {
  const [search, setSearch] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState("");
  const sortedTree = useMemo(
    () => sortFolderTree(tree, sortOrder),
    [tree, sortOrder]
  );
  const sortedSearchResults = useMemo(
    () => sortItems(searchResults, sortOrder),
    [searchResults, sortOrder]
  );
  const sortedNotes = useMemo(
    () => sortItems(notes, sortOrder),
    [notes, sortOrder]
  );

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

  const selectChat = useCallback((chatId) => {
    onSelectChat(chatId);
    onMobileClose();
  }, [onSelectChat, onMobileClose]);

  const unfiledNotes = sortedNotes.filter((note) => !note.folder_id);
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

      <div className="sidebar-workspace-switcher">
        <label className="visually-hidden" htmlFor="active-workspace-select">
          Espaço de trabalho atual
        </label>
        <select
          id="active-workspace-select"
          className="form-select form-select-sm"
          value={activeWorkspace?.id || ""}
          onChange={(event) => {
            const workspace = workspaces.find(
              (item) => item.id === event.target.value
            );
            if (workspace) onSelectWorkspace(workspace);
          }}
          aria-label="Espaço de trabalho atual"
        >
          {workspaces.map((workspace) => (
            <option key={workspace.id} value={workspace.id}>
              {workspace.name}
            </option>
          ))}
        </select>
        <ManageWorkspaceDialog
          workspace={activeWorkspace}
          canDelete={workspaces.length > 1}
          onRename={onRenameWorkspace}
          onDelete={onDeleteWorkspace}
          trigger={
            <button
              type="button"
              className="icon-button"
              aria-label="Gerenciar espaço de trabalho"
              title="Gerenciar espaço de trabalho"
            >
              <Settings2 size={17} />
            </button>
          }
        />
        <CreateWorkspaceDialog
          onCreate={onCreateWorkspace}
          trigger={
            <button
              type="button"
              className="icon-button"
              aria-label="Criar espaço de trabalho"
              title="Criar espaço de trabalho"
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

      <div className="sidebar-sort-control">
        <label htmlFor="sidebar-sort-order">Ordenar</label>
        <select
          id="sidebar-sort-order"
          className="form-select form-select-sm"
          value={sortOrder}
          onChange={(event) => onSortOrderChange(event.target.value)}
          aria-label="Ordenar pastas e notas"
        >
          <option value="name_asc">Nome (A–Z)</option>
          <option value="created_newest">Criação (mais recente)</option>
          <option value="created_oldest">Criação (mais antiga)</option>
          <option value="updated_newest">Modificação (mais recente)</option>
          <option value="updated_oldest">Modificação (mais antiga)</option>
        </select>
      </div>

      <div className="sidebar-scroll">
        {showingSearch ? (
          <section className="sidebar-section">
            <div className="sidebar-section-heading">Resultados</div>
            {sortedSearchResults.map((note) => (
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
                <MoveItemDialog
                  kind="note"
                  item={note}
                  tree={sortedTree}
                  currentParentId={note.folder_id}
                  onMove={onMoveNote}
                  trigger={
                    <button
                      type="button"
                      className="icon-button sidebar-move"
                      aria-label={`Mover nota ${note.title}`}
                      title="Mover nota"
                    >
                      <MoveRight size={15} />
                    </button>
                  }
                />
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
                <span>Chats com IA</span>
                <button
                  type="button"
                  className="icon-button sidebar-section-add"
                  title="Criar chat"
                  aria-label="Criar chat com IA"
                  onClick={onCreateChat}
                >
                  <Plus size={16} />
                </button>
              </div>
              {chats.map((chat) => (
                <div className="sidebar-note-row" key={chat.id}>
                  <button
                    type="button"
                    className={cn(
                      "sidebar-item",
                      selectedChatId === chat.id && "is-selected"
                    )}
                    onClick={() => selectChat(chat.id)}
                  >
                    <MessageSquareText size={15} />
                    <span className="sidebar-item-label">{chat.title}</span>
                  </button>
                  <button
                    type="button"
                    className="icon-button sidebar-delete"
                    aria-label={`Excluir conversa ${chat.title}`}
                    title="Excluir conversa"
                    onClick={() => onDeleteChat(chat.id)}
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              ))}
              {chats.length === 0 && (
                <p className="sidebar-empty">Suas conversas deste espaço aparecerão aqui.</p>
              )}
            </section>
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
              {sortedTree.map((node) => (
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
                  onMoveFolder={onMoveFolder}
                  onMoveNote={onMoveNote}
                  tree={sortedTree}
                />
              ))}
              {sortedTree.length === 0 && (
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
                  <MoveItemDialog
                    kind="note"
                    item={note}
                    tree={sortedTree}
                    currentParentId={note.folder_id}
                    onMove={onMoveNote}
                    trigger={
                      <button
                        type="button"
                        className="icon-button sidebar-move"
                        aria-label={`Mover nota ${note.title}`}
                        title="Mover nota"
                      >
                        <MoveRight size={15} />
                      </button>
                    }
                  />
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
        <ThemeSettingsDialog theme={theme} onSave={onSaveTheme} />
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
