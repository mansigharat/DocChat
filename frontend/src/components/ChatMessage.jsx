import { AlertCircle, Bot, User } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import SourceReference from './SourceReference';

export default function ChatMessage({ message, documentsById }) {
  const isUser = message.role === 'user';

  if (isUser) {
    return (
      <div className="flex justify-end gap-2.5">
        <div className="max-w-[82%] rounded-2xl rounded-tr-sm bg-[#14343B] px-4 py-2.5 text-sm leading-relaxed text-white shadow-2xs whitespace-pre-wrap">
          {message.content}
        </div>

        <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-[#FCEFC7] border border-[#DDE2DC] text-[#172326] mt-0.5">
          <User className="h-3.5 w-3.5" />
        </div>
      </div>
    );
  }

  return (
    <div className="flex justify-start gap-2.5">
      <div
        className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full border mt-0.5 ${message.isError
          ? 'border-[#B91C1C]/30 bg-red-50 text-[#B91C1C]'
          : 'border-[#DDE2DC] bg-[#FCEFC7] text-[#172326]'
          }`}
      >
        {message.isError ? (
          <AlertCircle className="h-3.5 w-3.5" />
        ) : (
          <Bot className="h-3.5 w-3.5" />
        )}
      </div>

      <div
        className={`max-w-[86%] rounded-2xl rounded-tl-sm border px-4 py-3 text-sm leading-relaxed shadow-2xs ${message.isError
          ? 'border-[#B91C1C]/30 bg-red-50/70 text-[#B91C1C]'
          : 'border-[#DDE2DC] bg-[#EEF0EA] text-[#172326]'
          }`}
      >
        <div className="space-y-2 break-words">
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              p: ({ children }) => (
                <p className="mb-2 last:mb-0">{children}</p>
              ),

              strong: ({ children }) => (
                <strong className="font-bold text-[#14343B]">
                  {children}
                </strong>
              ),

              h1: ({ children }) => (
                <h1 className="text-lg font-bold mt-3 mb-2">{children}</h1>
              ),

              h2: ({ children }) => (
                <h2 className="text-base font-bold mt-3 mb-2">{children}</h2>
              ),

              h3: ({ children }) => (
                <h3 className="text-sm font-bold mt-2 mb-1">{children}</h3>
              ),

              ul: ({ children }) => (
                <ul className="list-disc pl-5 space-y-1 my-2">
                  {children}
                </ul>
              ),

              ol: ({ children }) => (
                <ol className="list-decimal pl-5 space-y-1 my-2">
                  {children}
                </ol>
              ),

              li: ({ children }) => <li>{children}</li>,

              code: ({ children, className }) => (
                <code
                  className={`rounded bg-[#DDE2DC] px-1 py-0.5 text-[0.9em] font-mono text-[#172326] ${className || ''
                    }`}
                >
                  {children}
                </code>
              ),

              pre: ({ children }) => (
                <pre className="overflow-x-auto rounded-lg bg-[#14343B] text-[#F8FAFC] p-4 my-3 text-xs leading-relaxed [&_code]:bg-transparent [&_code]:text-inherit [&_code]:p-0 [&_code]:rounded-none">
                  {children}
                </pre>
              ),

              blockquote: ({ children }) => (
                <blockquote className="border-l-2 border-[#14343B] pl-3 italic my-2">
                  {children}
                </blockquote>
              ),

              a: ({ children, href }) => (
                <a
                  href={href}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-700 underline"
                >
                  {children}
                </a>
              ),
            }}
          >
            {message.content || ''}
          </ReactMarkdown>
        </div>

        <SourceReference
          sources={message.sources}
          documentsById={documentsById}
        />
      </div>
    </div>
  );
}
