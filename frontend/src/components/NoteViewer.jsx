import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Check, Copy, X } from "lucide-react";

function getTextContent(children) {
  return Array.isArray(children)
    ? children.map(getTextContent).join("")
    : typeof children === "string" || typeof children === "number"
      ? String(children)
      : children?.props
        ? getTextContent(children.props.children)
        : "";
}

function MarkdownCodeBlock({ children, ...props }) {
  const [copyState, setCopyState] = useState("idle");
  const feedbackTimeout = useRef(null);

  useEffect(
    () => () => {
      if (feedbackTimeout.current !== null) {
        window.clearTimeout(feedbackTimeout.current);
      }
    },
    []
  );

  const showCopyState = (state) => {
    setCopyState(state);
    if (feedbackTimeout.current !== null) {
      window.clearTimeout(feedbackTimeout.current);
    }
    feedbackTimeout.current = window.setTimeout(() => {
      setCopyState("idle");
      feedbackTimeout.current = null;
    }, 1500);
  };

  const handleCopy = async () => {
    try {
      if (!navigator.clipboard?.writeText) {
        throw new Error("Clipboard API is not available");
      }

      await navigator.clipboard.writeText(getTextContent(children));
      showCopyState("copied");
    } catch (error) {
      console.error("Failed to copy code block:", error);
      showCopyState("error");
    }
  };

  const label =
    copyState === "copied"
      ? "Copiado"
      : copyState === "error"
        ? "Falha ao copiar"
        : "Copiar";

  return (
    <div className="markdown-code-block">
      <div className="markdown-code-toolbar">
        <button
          type="button"
          onClick={handleCopy}
          className="btn btn-sm btn-outline-secondary markdown-copy-button"
          aria-label={label}
          title={label}
        >
          {copyState === "copied" ? (
            <Check className="icon-xs" aria-hidden="true" />
          ) : copyState === "error" ? (
            <X className="icon-xs" aria-hidden="true" />
          ) : (
            <Copy className="icon-xs" aria-hidden="true" />
          )}
        </button>
      </div>
      <pre {...props}>{children}</pre>
    </div>
  );
}

function parseChecklistBlocks(content) {
  const lines = content.split("\n");

  const blocks = [];

  let i = 0;

  while (i < lines.length) {
    const match = lines[i].match(/^(\s*)-\s\[([ x])\]\s*(.*)$/);

    if (match) {
      const items = [];

      const startLine = i;

      while (i < lines.length) {
        const m = lines[i].match(/^(\s*)-\s\[([ x])\]\s*(.*)$/);

        if (m) {
          items.push({
            checked: m[2] === "x",
            text: m[3],
            lineIndex: i,
          });

          i++;
        } else {
          break;
        }
      }

      blocks.push({ type: "checklist", startLine, items });
    } else {
      const startLine = i;

      const normalLines = [];

      while (
        i < lines.length &&
        !lines[i].match(/^(\s*)-\s\[([ x])\]\s*(.*)$/)
      ) {
        normalLines.push(lines[i]);
        i++;
      }

      blocks.push({ type: "markdown", content: normalLines.join("\n"), startLine });
    }
  }

  return blocks;
}

export function NoteViewer({
  content,
  onLinkClick,
  onContentChange,
  images = [],
  getImageBase64Src,
}) {
  const blocks = useMemo(() => parseChecklistBlocks(content), [content]);
  const imageIds = useMemo(
    () => new Set(images.map((image) => image.id)),
    [images]
  );

  const [imageSources, setImageSources] = useState({});
  const [imageLoadErrors, setImageLoadErrors] = useState({});

  useEffect(() => {
    if (!getImageBase64Src) return undefined;

    const referencedIds = new Set();
    const imageMarkdown = /\/notes\/images\/([^/?#\s)]+)\/file(?:[?#][^\s)]*)?/g;
    let match;
    while ((match = imageMarkdown.exec(content)) !== null) {
      const imageId = match[1];
      if (imageId && imageIds.has(imageId)) referencedIds.add(imageId);
    }

    const missingIds = [...referencedIds].filter(
      (imageId) => !imageSources[imageId] && !imageLoadErrors[imageId]
    );
    if (missingIds.length === 0) return undefined;

    let cancelled = false;
    Promise.all(
      missingIds.map(async (imageId) => {
        try {
          return { imageId, source: await getImageBase64Src(imageId) };
        } catch (error) {
          console.error(`Failed to load image ${imageId}:`, error);
          return { imageId, error: true };
        }
      })
    ).then((results) => {
      if (cancelled) return;
      setImageSources((current) => ({
        ...current,
        ...Object.fromEntries(
          results
            .filter((result) => result.source)
            .map(({ imageId, source }) => [imageId, source])
        ),
      }));
      setImageLoadErrors((current) => ({
        ...current,
        ...Object.fromEntries(
          results
            .filter((result) => result.error)
            .map(({ imageId }) => [imageId, true])
        ),
      }));
    });

    return () => {
      cancelled = true;
    };
  }, [content, getImageBase64Src, imageIds, imageLoadErrors, imageSources]);

  const handleToggle = useCallback(
    (item) => {
      if (!onContentChange) return;

      const lines = content.split("\n");

      const line = lines[item.lineIndex];

      const newLine = line.replace(item.checked ? "[x]" : "[ ]", item.checked ? "[ ]" : "[x]");

      lines[item.lineIndex] = newLine;

      onContentChange(lines.join("\n"));
    },
    [content, onContentChange]
  );

  const convertWikiLinks = (text) =>
    text.replace(/\[\[((?:[^\]]|\](?!\]))+)\]\]/g, (_match, title) => `[${title}](#wiki-${encodeURIComponent(title)})`);

  const markdownComponents = useMemo(() => ({
    pre: MarkdownCodeBlock,
    a: ({ href, children }) => {
      if (typeof href === "string" && href.startsWith("#wiki-")) {
        const title = decodeURIComponent(href.replace("#wiki-", ""));
        return (
          <button
            type="button"
            onClick={() => onLinkClick?.(title)}
            className="d-inline text-primary text-decoration-underline text-underline-offset hover-text-body fw-medium cursor-pointer bg-transparent border-0 p-0"
          >
            {children}
          </button>
        );
      }

      return (
        <a
          href={href}
          target="_blank"
          rel="noopener noreferrer"
          className="text-primary text-decoration-underline text-underline-offset"
        >
          {children}
        </a>
      );
    },
    img: ({ src, alt, title, ...rest }) => {
      if (!src) return <img src={src} alt={alt} {...rest} />;

      const imageId = src.match(
        /\/notes\/images\/([^/?#]+)\/file(?:[?#].*)?$/
      )?.[1];

      if (imageId) {
        if (!imageIds.has(imageId)) {
          return <span role="alert">Imagem não encontrada.</span>;
        }

        if (imageSources[imageId]) {
          const alignment = title?.match(/^align:(left|center|right)$/)?.[1];
          const style = alignment
            ? {
                ...rest.style,
                display: "block",
                maxWidth: "100%",
                height: "auto",
                marginLeft: alignment === "right" || alignment === "center" ? "auto" : 0,
                marginRight: alignment === "left" || alignment === "center" ? "auto" : 0,
              }
            : rest.style;
          return (
            <img
              src={imageSources[imageId]}
              alt={alt}
              title={title}
              {...rest}
              style={style}
            />
          );
        }

        return (
          <span role={imageLoadErrors[imageId] ? "alert" : undefined}>
            {imageLoadErrors[imageId]
              ? "Não foi possível carregar a imagem."
              : "Carregando imagem..."}
          </span>
        );
      }

      return <img src={src} alt={alt} title={title} {...rest} />;
    },
  }), [imageIds, imageLoadErrors, imageSources, onLinkClick]);

  return (
    <div className="markdown-preview">
      {blocks.map((block, idx) => {
        if (block.type === "markdown") {
          const processedContent = convertWikiLinks(block.content);

          return (
            <ReactMarkdown
              key={idx}
              remarkPlugins={[remarkGfm]}
              components={markdownComponents}
            >
              {processedContent}
            </ReactMarkdown>
          );
        } else {
          return (
            <ul key={idx} className="d-grid gap-1">
              {block.items.map((item) => (
                <li key={item.lineIndex} className="d-flex align-items-start gap-2">
                  <input
                    type="checkbox"
                    checked={item.checked}
                    onChange={() => handleToggle(item)}
                    className="form-check-input mt-1"
                  />

                  <span className={item.checked ? "text-decoration-line-through text-secondary" : ""}>
                    {item.text}
                  </span>
                </li>
              ))}
            </ul>
          );
        }
      })}
    </div>
  );
}