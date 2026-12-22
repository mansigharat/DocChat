import { Loader2 } from 'lucide-react';

export default function LoadingIndicator({
  variant = 'spinner',
  label = '',
  size = 'md',
  className = '',
}) {
  if (variant === 'dots') {
    return (
      <div
        className={`inline-flex items-center gap-1.5 text-[#53666A] ${className}`}
        role="status"
        aria-live="polite"
        aria-label={label || 'Generating response'}
      >
        <span className="h-1.5 w-1.5 rounded-full bg-[#14343B] animate-bounce [animation-delay:-0.3s]" />
        <span className="h-1.5 w-1.5 rounded-full bg-[#14343B] animate-bounce [animation-delay:-0.15s]" />
        <span className="h-1.5 w-1.5 rounded-full bg-[#14343B] animate-bounce" />
        {label ? <span className="ml-1.5 text-xs font-medium text-[#53666A]">{label}</span> : null}
      </div>
    );
  }

  const sizeClass =
    size === 'sm' ? 'h-4 w-4' : size === 'lg' ? 'h-7 w-7' : 'h-5 w-5';

  return (
    <div
      className={`inline-flex items-center gap-2 text-[#53666A] ${className}`}
      role="status"
      aria-live="polite"
    >
      <Loader2 className={`${sizeClass} animate-spin text-[#14343B]`} />
      {label ? <span className="text-sm font-medium">{label}</span> : null}
    </div>
  );
}
