interface FormFeedbackProps {
  type: "error" | "success" | "info";
  message: string | null | undefined;
}

export function FormFeedback({ type, message }: FormFeedbackProps) {
  if (!message) return null;

  const borderColor =
    type === "error"
      ? "var(--color-error)"
      : type === "success"
      ? "var(--color-success)"
      : "var(--color-primary)";

  return (
    <div
      role={type === "error" ? "alert" : "status"}
      style={{
        padding: "0.75rem 1rem",
        borderRadius: "var(--radius-sm)",
        border: `1px solid ${borderColor}`,
        background: "var(--color-surface)",
        color: borderColor,
        fontSize: "0.95rem",
        marginBottom: "1rem",
      }}
    >
      {message}
    </div>
  );
}