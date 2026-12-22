import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, FileText, Sparkles } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { extractErrorMessage } from '../utils/formatters';
import LoadingIndicator from '../components/LoadingIndicator';

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setIsSubmitting(true);

    try {
      await register({
        username: username.trim(),
        email: email.trim(),
        password,
      });
      navigate('/', { replace: true });
    } catch (err) {
      setError(
        extractErrorMessage(err, 'Unable to create account. Please check your details.')
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#F5F6F2] px-4 py-12">
      <div className="w-full max-w-md">
        {/* Brand Header */}
        <div className="mb-8 flex flex-col items-center text-center">
          <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-[#14343B] text-[#F2B21B] shadow-xs">
            <FileText className="h-6 w-6" />
          </div>
          <div className="inline-flex items-center gap-1.5 rounded-full border border-[#DDE2DC] bg-[#FCEFC7] px-3 py-1 text-xs font-medium text-[#172326] mb-2">
            <Sparkles className="h-3.5 w-3.5 text-[#172326]" />
            <span>AI Document Assistant</span>
          </div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#172326]">
            Create your DocChat account
          </h1>
          <p className="mt-1.5 text-sm text-[#53666A]">
            Upload documents, generate summaries, and ask grounded questions.
          </p>
        </div>

        {/* Sign-up Card */}
        <div className="rounded-2xl border border-[#DDE2DC] bg-white p-7 shadow-xs">
          {error ? (
            <div
              role="alert"
              className="mb-5 rounded-xl border border-[#B91C1C]/30 bg-red-50/80 px-4 py-3 text-sm text-[#B91C1C]"
            >
              {error}
            </div>
          ) : null}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label
                htmlFor="register-username"
                className="block text-xs font-medium uppercase tracking-wide text-[#53666A] mb-1.5"
              >
                Username
              </label>
              <input
                id="register-username"
                name="username"
                type="text"
                autoComplete="username"
                spellCheck={false}
                autoCapitalize="none"
                enterKeyHint="next"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Choose a username"
                className="w-full rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] px-3.5 py-2.5 text-sm text-[#172326] placeholder:text-[#53666A]/70 focus:border-[#14343B] focus:bg-white focus:outline-none focus:ring-2 focus:ring-[#14343B]/15 transition"
              />
            </div>

            <div>
              <label
                htmlFor="register-email"
                className="block text-xs font-medium uppercase tracking-wide text-[#53666A] mb-1.5"
              >
                Email
              </label>
              <input
                id="register-email"
                name="email"
                type="email"
                autoComplete="email"
                spellCheck={false}
                enterKeyHint="next"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@company.com"
                className="w-full rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] px-3.5 py-2.5 text-sm text-[#172326] placeholder:text-[#53666A]/70 focus:border-[#14343B] focus:bg-white focus:outline-none focus:ring-2 focus:ring-[#14343B]/15 transition"
              />
            </div>

            <div>
              <label
                htmlFor="register-password"
                className="block text-xs font-medium uppercase tracking-wide text-[#53666A] mb-1.5"
              >
                Password
              </label>
              <div className="relative">
                <input
                  id="register-password"
                  name="password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  enterKeyHint="done"
                  required
                  minLength={8}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Minimum 8 characters"
                  className="w-full rounded-xl border border-[#DDE2DC] bg-[#F5F6F2] px-3.5 py-2.5 pr-10 text-sm text-[#172326] placeholder:text-[#53666A]/70 focus:border-[#14343B] focus:bg-white focus:outline-none focus:ring-2 focus:ring-[#14343B]/15 transition"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((prev) => !prev)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded-lg p-1.5 text-[#53666A] hover:bg-[#FCEFC7] hover:text-[#172326] focus:outline-none focus:ring-2 focus:ring-[#14343B]/20 transition"
                >
                  {showPassword ? (
                    <EyeOff className="h-4 w-4" />
                  ) : (
                    <Eye className="h-4 w-4" />
                  )}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="mt-2 flex w-full items-center justify-center gap-2 rounded-xl bg-[#F2B21B] px-4 py-2.5 text-sm font-semibold text-[#172326] shadow-xs hover:bg-[#DC9F0F] focus:outline-none focus:ring-2 focus:ring-[#14343B]/25 disabled:bg-[#DDE2DC] disabled:text-[#53666A] disabled:cursor-not-allowed transition cursor-pointer"
            >
              {isSubmitting ? (
                <>
                  <LoadingIndicator size="sm" />
                  <span>Creating account...</span>
                </>
              ) : (
                <span>Create Account</span>
              )}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-[#53666A]">
            Already have an account?{' '}
            <Link
              to="/login"
              className="font-medium text-[#14343B] underline underline-offset-4 hover:text-[#172326]"
            >
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
