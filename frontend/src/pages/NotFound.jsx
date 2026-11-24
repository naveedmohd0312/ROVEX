import Button from '../components/ui/Button';
import Logo from '../components/layout/Logo';

export default function NotFound() {
  return (
    <div className="min-h-screen grid place-items-center px-5">
      <div className="text-center flex flex-col items-center gap-4">
        <Logo to="/" />
        <h1 className="page-title mt-4">That page does not exist</h1>
        <p className="text-muted max-w-sm">The link may be wrong or the page may have moved.</p>
        <Button variant="primary" to="/">Go to ROVEX</Button>
      </div>
    </div>
  );
}
