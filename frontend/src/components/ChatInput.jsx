import { useRef, useState } from 'react';
import { ArrowUp } from 'lucide-react';

export default function ChatInput({
  onSend,
  disabled,
  isGenerating,
  placeholder,
}) {
  const [value, setValue] = useState('');
  const textareaRef = useRef(null);

  function adjustHeight() {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 140)}px`;
  }

  function handleSend() {
    const trimmed = value.trim();
    if (!trimmed || disabled || isGenerating) return;
    onSend(trimmed);
    setValue('');
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  const canSend = Boolean(value.trim()) && !disabled && !isGenerating;

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        handleSend();
      }}
      className="rounded-2xl border border-[#DDE2DC] bg-white p-2 shadow-2xs focus-within:border-[#14343B] focus-within:ring-2 focus-within:ring-[#14343B]/15 transition"
    >
      <div className="flex items-end gap-2">
        <label htmlFor="rag-chat-input" className="sr-only">
          Ask a question about your document
        </label>
        <textarea
          ref={textareaRef}
          id="rag-chat-input"
          rows={1}
          value={value}
          disabled={disabled}
          onChange={(e) => {
            setValue(e.target.value);
            adjustHeight();
          }}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          className="max-h-[140px] min-h-[40px] flex-1 resize-none bg-transparent px-2.5 py-2 text-sm text-[#172326] placeholder:text-[#53666A]/70 focus:outline-none disabled:cursor-not-allowed disabled:opacity-60"
        />

        <button
          type="submit"
          disabled={!canSend}
          aria-label="Send message"
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#F2B21B] text-[#172326] hover:bg-[#DC9F0F] focus:outline-none focus:ring-2 focus:ring-[#14343B]/25 disabled:bg-[#EEF0EA] disabled:text-[#53666A]/60 disabled:cursor-not-allowed transition cursor-pointer"
        >
          <ArrowUp className="h-4 w-4" />
        </button>
      </div>
      <div className="mt-1 flex items-center justify-between px-2.5 pb-0.5 text-[11px] text-[#53666A]">
        <span>Enter to send · Shift + Enter for new line</span>
      </div>
    </form>
  );
}
