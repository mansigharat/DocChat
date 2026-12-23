
import { useEffect } from 'react';
import { AlertTriangle } from 'lucide-react';

export default function ConfirmDeleteModal({
  dialogRef,
  document,
  isDeleting,
  onConfirm,
  onCancel,
}) {
  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;

    if (!('closedBy' in HTMLDialogElement.prototype)) {
      const handleClick = (event) => {
        if (event.target !== dialog) return;
        const rect = dialog.getBoundingClientRect();
        const inside =
          rect.top <= event.clientY &&
          event.clientY <= rect.top + rect.height &&
          rect.left <= event.clientX &&
          event.clientX <= rect.left + rect.width;
        if (!inside) {
          dialog.close();
        }
      };
      dialog.addEventListener('click', handleClick);
      return () => dialog.removeEventListener('click', handleClick);
    }
  }, [dialogRef]);

  return (
    <dialog
      ref={dialogRef}
      closedby="any"
      aria-labelledby="confirm-delete-title"
      onClose={onCancel}
      className="m-auto w-full max-w-md rounded-2xl border border-[#DDE2DC] bg-white p-6 text-[#172326] shadow-lg"
    >
      <div className="flex items-start gap-3.5">
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-red-50 text-[#B91C1C] border border-[#B91C1C]/25">
          <AlertTriangle className="h-5 w-5" />
        </div>
        <div>
          <h1
            id="confirm-delete-title"
            className="text-base font-semibold text-[#172326]"
          >
            Delete document?
          </h1>
          <p className="mt-1.5 text-sm text-[#53666A]">
            Are you sure you want to delete{' '}
            <span className="font-medium text-[#172326]">
              {document?.title}
            </span>
            ? This will remove the file and all indexed chunks permanently.
          </p>
        </div>
      </div>

      <div className="mt-6 flex items-center justify-end gap-2.5">
        <button
          type="button"
          autoFocus
          onClick={() => dialogRef.current?.close()}
          disabled={isDeleting}
          className="rounded-xl border border-[#DDE2DC] bg-white px-4 py-2 text-sm font-medium text-[#172326] hover:bg-[#F5F6F2] focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 transition cursor-pointer"
        >
          Cancel
        </button>
        <button
          type="button"
          onClick={onConfirm}
          disabled={isDeleting}
          className="rounded-xl bg-[#B91C1C] px-4 py-2 text-sm font-medium text-white hover:bg-red-800 focus:outline-none focus:ring-2 focus:ring-[#B91C1C]/30 disabled:opacity-60 disabled:cursor-not-allowed transition cursor-pointer"
        >
          {isDeleting ? 'Deleting...' : 'Delete'}
        </button>
      </div>
    </dialog>
  );
}
