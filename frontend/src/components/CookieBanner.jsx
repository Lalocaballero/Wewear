import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

const CookieBanner = () => {
  const [showBanner, setShowBanner] = useState(false);

  useEffect(() => {
    const consent = localStorage.getItem('cookie_consent');
    if (!consent) {
      setShowBanner(true);
    }
  }, []);

  const handleAccept = () => {
    localStorage.setItem('cookie_consent', 'true');
    setShowBanner(false);
  };

  const handleDecline = () => {
    localStorage.setItem('cookie_consent', 'declined');
    setShowBanner(false);
  };

  if (!showBanner) {
    return null;
  }

  return (
    <div className="fixed bottom-0 left-0 right-0 bg-midnight-ink text-cloud-white p-4 z-50">
      <div className="container mx-auto flex flex-col md:flex-row justify-between items-center">
        <p className="text-sm mb-4 md:mb-0">
          We use cookies to enhance your experience. By continuing to visit this site you agree to our use of cookies.
          <Link to="/cookie-policy" className="underline ml-2">Cookie Policy</Link>
        </p>
        <div className="flex items-center">
          <button
            onClick={handleDecline}
            className="bg-secondary text-white px-5 py-2 rounded-full font-medium text-sm hover:bg-opacity-90 transition-colors mr-2"
          >
            Decline
          </button>
          <button
            onClick={handleAccept}
            className="bg-sunrise-coral text-white px-5 py-2 rounded-full font-medium text-sm hover:bg-opacity-90 transition-colors"
          >
            Accept
          </button>
        </div>
      </div>
    </div>
  );
};

export default CookieBanner;
