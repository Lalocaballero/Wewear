// src/components/GoogleSignInButton.jsx

import React, { useEffect } from 'react';

const GoogleSignInButton = () => {

  const handleGoogleSignIn = (response) => {
    // This function will be called when the user successfully signs in
    // The 'response.credential' is the JWT token you'll send to your backend
    console.log("Encoded JWT ID token: " + response.credential);
    
    // TODO: Send this token to your backend for verification and login/registration
    // For now, we'll redirect, but you'll replace this with a call to your wardrobeStore
    window.location.href = `/api/auth/google/callback?token=${response.credential}`;
  };

  useEffect(() => {
    // Load the Google Sign-In script
    const script = document.createElement('script');
    script.src = 'https://accounts.google.com/gsi/client';
    script.async = true;
    script.defer = true;
    document.body.appendChild(script);

    script.onload = () => {
      if (window.google) {
        // Initialize the Google client
        window.google.accounts.id.initialize({
          client_id: process.env.REACT_APP_GOOGLE_CLIENT_ID, // Your Google Client ID from .env
          callback: handleGoogleSignIn,
        });

        // Render the button in the div with the id 'googleSignInButton'
        window.google.accounts.id.renderButton(
          document.getElementById('googleSignInButton'),
          { theme: 'outline', size: 'large', text: 'signin_with', width: '300' } // Customize the button
        );

        // Optional: Prompt for one-tap sign-in
        window.google.accounts.id.prompt(); 
      }
    };

    // Cleanup script on component unmount
    return () => {
      document.body.removeChild(script);
    };
  }, []);

  // This is the empty div where Google will render the button
  return <div id="googleSignInButton"></div>;
};

export default GoogleSignInButton;