import { useId, useState } from "react";
import type { ComponentProps } from "react";

/** Password input with a button to show what has been typed. */
export function PasswordField({ label, ...input }: { label: string } & Omit<ComponentProps<"input">, "type" | "id">) {
  const id = useId();
  const [isVisible, setIsVisible] = useState(false);

  return <div className="password-field">
    <label htmlFor={id}>{label}</label>
    <div>
      <input {...input} id={id} type={isVisible ? "text" : "password"} />
      <button type="button" aria-label={isVisible ? "Hide password" : "Show password"} aria-controls={id} onClick={() => setIsVisible(!isVisible)}>{isVisible ? "Hide" : "Show"}</button>
    </div>
  </div>;
}
