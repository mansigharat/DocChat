import { AlertCircle, Bot, User } from 'lucide-react';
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
        className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full border mt-0.5 ${
          message.isError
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
        className={`max-w-[86%] rounded-2xl rounded-tl-sm border px-4 py-3 text-sm leading-relaxed shadow-2xs ${
          message.isError
            ? 'border-[#B91C1C]/30 bg-red-50/70 text-[#B91C1C]'
            : 'border-[#DDE2DC] bg-[#EEF0EA] text-[#172326]'
        }`}
      >
        <div className="whitespace-pre-wrap">{message.content}</div>
        <SourceReference
          sources={message.sources}
          documentsById={documentsById}
        />
      </div>
    </div>
  );
}
