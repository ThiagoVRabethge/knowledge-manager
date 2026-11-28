import { forwardRef } from "react";

const variants = {
  default: "primary",
  destructive: "danger",
  outline: "outline-secondary",
  secondary: "secondary",
  ghost: "link",
  link: "link",
};

export const Button = forwardRef(function Button(
  { className = "", variant = "default", size, type = "button", ...props },
  ref
) {
  const variantClass = variants[variant] || variant;
  const sizeClass =
    size === "sm"
      ? "btn-sm"
      : size === "lg"
        ? "btn-lg"
        : size === "icon"
          ? "square-control"
          : "";
  const ghostClass = variant === "ghost" ? "text-body text-decoration-none" : "";

  return (
    <button
      ref={ref}
      type={type}
      className={`btn btn-${variantClass} ${sizeClass} ${ghostClass} ${className}`.trim()}
      {...props}
    />
  );
});
