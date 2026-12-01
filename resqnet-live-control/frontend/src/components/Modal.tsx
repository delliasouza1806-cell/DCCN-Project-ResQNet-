import React from 'react';
import { AlertTriangle, X } from 'lucide-react';

interface ModalProps {
  open: boolean;
  title: string;
  message: string;
  confirmLabel?: string;
  cancelLabel?: string;
  variant?: 'danger' | 'warning' | 'info';
  onConfirm: () => void;
  onCancel: () => void;
}

export const Modal: React.FC<ModalProps> = ({
  open,
  title,
  message,
  confirmLabel = 'Confirm',
  cancelLabel = 'Cancel',
  variant = 'warning',
  onConfirm,
  onCancel,
}) => {
  if (!open) return null;

  const confirmClass =
    variant === 'danger'
      ? 'noc-btn-danger'
      : variant === 'warning'
      ? 'noc-btn bg-accent-orange text-gray-900 hover:bg-orange-400'
      : 'noc-btn-primary';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
        onClick={onCancel}
      />
      {/* Dialog */}
      <div className="relative bg-noc-card border border-noc-border rounded-xl shadow-2xl w-full max-w-md mx-4 animate-in fade-in">
        <div className="flex items-center justify-between p-5 border-b border-noc-border">
          <div className="flex items-center gap-3">
            <AlertTriangle
              size={20}
              className={
                variant === 'danger'
                  ? 'text-accent-red'
                  : variant === 'warning'
                  ? 'text-accent-orange'
                  : 'text-accent-cyan'
              }
            />
            <h2 className="text-lg font-semibold text-gray-100">{title}</h2>
          </div>
          <button
            onClick={onCancel}
            className="p-1 rounded-lg hover:bg-noc-border text-gray-400 hover:text-gray-200 transition-colors"
          >
            <X size={18} />
          </button>
        </div>
        <div className="p-5">
          <p className="text-sm text-gray-300 leading-relaxed">{message}</p>
        </div>
        <div className="flex items-center justify-end gap-3 px-5 py-4 border-t border-noc-border">
          <button onClick={onCancel} className="noc-btn-secondary">
            {cancelLabel}
          </button>
          <button onClick={onConfirm} className={confirmClass}>
            {confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
};
