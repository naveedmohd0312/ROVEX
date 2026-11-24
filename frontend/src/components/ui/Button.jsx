import { Loader2 } from 'lucide-react';
import { Link } from 'react-router-dom';

const variants = {
  default: '', primary: 'btn-primary', dark: 'btn-dark', outlineDark: 'btn-outline-dark', danger: 'btn-danger',
};

export default function Button({ variant = 'default', size, loading, icon: Icon, to, children, className = '', disabled, ...rest }) {
  const cls = `btn ${variants[variant] || ''} ${size === 'sm' ? 'btn-sm' : ''} ${className}`;
  const content = (
    <>
      {loading ? <Loader2 size={size === 'sm' ? 15 : 18} className="animate-spin" /> : Icon ? <Icon size={size === 'sm' ? 15 : 18} /> : null}
      {children}
    </>
  );
  if (to && !disabled) return <Link to={to} className={cls} {...rest}>{content}</Link>;
  return <button type="button" className={cls} disabled={disabled || loading} {...rest}>{content}</button>;
}
