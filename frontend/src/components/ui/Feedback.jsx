import { AlertCircle, Inbox, Loader2, RefreshCw } from 'lucide-react';
import Button from './Button';

export function Loader({ label = 'Loading' }) {
  return (
    <div className="flex items-center justify-center gap-3 py-16 text-muted" role="status">
      <Loader2 className="animate-spin" size={20} /><span>{label}</span>
    </div>
  );
}

export function PageLoader({ label }) {
  return <div className="min-h-screen grid place-items-center bg-bg"><Loader label={label} /></div>;
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="card flex flex-col items-center text-center gap-3 py-10" role="alert">
      <AlertCircle className="text-bad" size={28} />
      <p className="max-w-md">{message || 'Something went wrong.'}</p>
      {onRetry && <Button size="sm" icon={RefreshCw} onClick={onRetry}>Try again</Button>}
    </div>
  );
}

export function Empty({ icon: Icon = Inbox, title, text, action }) {
  return (
    <div className="border border-dashed border-line rounded-[20px] flex flex-col items-center text-center gap-2 py-10 px-6">
      <Icon className="text-muted" size={28} />
      <p className="font-display font-bold text-[17px]">{title}</p>
      {text && <p className="text-muted max-w-md text-[14.5px]">{text}</p>}
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}

/** Shows loading / error / empty / content in one place so every screen handles all four. */
export function Async({ loading, error, onRetry, empty, emptyProps, children, label }) {
  if (loading) return <Loader label={label} />;
  if (error) return <ErrorState message={error} onRetry={onRetry} />;
  if (empty) return <Empty {...emptyProps} />;
  return children;
}

export function PageHeader({ title, subtitle, actions, back }) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-6">
      <div className="min-w-0">
        {back}
        <h1 className="page-title break-words">{title}</h1>
        {subtitle && <p className="text-muted mt-1.5">{subtitle}</p>}
      </div>
      {actions && <div className="flex flex-wrap gap-2.5">{actions}</div>}
    </div>
  );
}
