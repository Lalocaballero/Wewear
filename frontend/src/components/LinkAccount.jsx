import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import useWardrobeStore from '../store/wardrobeStore';
import toast from 'react-hot-toast';

const LinkAccount = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [password, setPassword] = useState('');
  const [token, setToken] = useState(null);
  const { linkGoogleAccount, loading, error, clearError } = useWardrobeStore();

  useEffect(() => {
    const tokenFromUrl = searchParams.get('token');
    if (tokenFromUrl) {
      setToken(tokenFromUrl);
    } else {
      toast.error("No linking token found. Please try signing in again.");
      navigate('/login');
    }
  }, [searchParams, navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    clearError();
    if (!token) {
      toast.error("Missing account linking token.");
      return;
    }
    const result = await linkGoogleAccount(token, password);
    if (result.success) {
      toast.success('Account linked successfully! Welcome back.');
      navigate('/dashboard');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8 bg-cloud-white dark:bg-midnight-ink">
      <div className="max-w-md w-full space-y-8">
        <div>
          <h2 className="mt-6 text-center text-3xl font-poppins font-bold">Link Your Google Account</h2>
          <p className="mt-2 text-center text-sm font-inter">
            An account with this email already exists. To securely link your Google account, please enter your password.
          </p>
        </div>
        <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
          <div className="space-y-4 font-inter">
            <div>
              <label htmlFor="password" className="block text-sm font-medium mb-1">Password</label>
              <input 
                id="password" 
                name="password" 
                type="password" 
                required 
                className="w-full" 
                value={password} 
                onChange={(e) => setPassword(e.target.value)} 
              />
            </div>
          </div>

          {error && (
            <div className="bg-destructive/10 dark:bg-destructive/20 border border-destructive/50 text-destructive dark:text-destructive px-4 py-3 rounded-lg text-center">
              <p>{error}</p>
            </div>
          )}

          <div>
            <button
              type="submit"
              disabled={loading || !password}
              className="group relative w-full flex justify-center btn btn-primary"
            >
              {loading ? 'Linking...' : 'Link Account & Sign In'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default LinkAccount;
