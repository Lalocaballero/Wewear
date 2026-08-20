import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { PhotoIcon, XMarkIcon, CameraIcon } from '@heroicons/react/24/outline';
import CameraModal from './CameraModal';
import { API_BASE } from '../store/wardrobeStore';

const ImageUpload = ({ onImagesUploaded, className = '' }) => {
  const [uploading, setUploading] = useState(false);
  const [previews, setPreviews] = useState([]);
  const [error, setError] = useState(null);
  const [isCameraOpen, setIsCameraOpen] = useState(false);

  const compressImage = useCallback((imageFile, quality = 0.8, maxWidth = 1024, maxHeight = 1024) => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(imageFile);
      reader.onload = (event) => {
        const img = new Image();
        img.src = event.target.result;
        img.onload = () => {
          const canvas = document.createElement('canvas');
          let width = img.width;
          let height = img.height;

          if (width > height) {
            if (width > maxWidth) {
              height *= maxWidth / width;
              width = maxWidth;
            }
          } else {
            if (height > maxHeight) {
              width *= maxHeight / height;
              height = maxHeight;
            }
          }

          canvas.width = width;
          canvas.height = height;
          const ctx = canvas.getContext('2d');
          ctx.drawImage(img, 0, 0, width, height);

          canvas.toBlob(
            (blob) => {
              if (blob) {
                const compressedFile = new File([blob], imageFile.name, {
                  type: 'image/jpeg',
                  lastModified: Date.now(),
                });
                resolve(compressedFile);
              } else {
                reject(new Error('Canvas toBlob failed'));
              }
            },
            'image/jpeg',
            quality
          );
        };
        img.onerror = (e) => reject(new Error('Image loading failed'));
      };
      reader.onerror = (e) => reject(new Error('FileReader failed'));
    });
  }, []);

  const onDrop = useCallback(async (acceptedFiles) => {
    setError(null);
    if (acceptedFiles.length > 15) {
      setError("You can upload a maximum of 15 images at a time.");
      return;
    }

    let totalSize = 0;
    for (const file of acceptedFiles) {
      if (file.size > 10 * 1024 * 1024) {
        setError(`File ${file.name} is larger than 10MB.`);
        return;
      }
      totalSize += file.size;
    }

    if (totalSize > 50 * 1024 * 1024) {
      setError("The total size of the batch cannot exceed 50MB.");
      return;
    }

    setUploading(true);
    setPreviews(acceptedFiles.map(file => Object.assign(file, { preview: URL.createObjectURL(file) })));
    
    const formData = new FormData();
    for (const file of acceptedFiles) {
        const compressedFile = await compressImage(file);
        formData.append('files', compressedFile);
    }

    try {
        const response = await fetch(`${API_BASE}/upload-images`, { // Note the new endpoint name
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Upload failed');
        }

        const data = await response.json();
        if (onImagesUploaded) {
            onImagesUploaded(data.image_urls);
        }
    } catch (err) {
        console.error('Upload error:', err);
        setError(err.message || 'An unknown error occurred during upload.');
    } finally {
        setUploading(false);
    }
  }, [compressImage, onImagesUploaded]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp'] },
    multiple: true,
    disabled: uploading
  });

  const removePreview = (index) => {
    setPreviews(previews.filter((_, i) => i !== index));
  };

  const handleCapture = useCallback((imageBlob) => {
    const capturedFile = new File([imageBlob], `capture-${Date.now()}.jpg`, { type: 'image/jpeg' });
    onDrop([capturedFile]);
  }, [onDrop]);

  return (
    <div className={`space-y-2 ${className}`}>
      <CameraModal 
        isOpen={isCameraOpen}
        onClose={() => setIsCameraOpen(false)}
        onCapture={handleCapture}
      />
      {previews.length > 0 ? (
        <div className="grid grid-cols-3 gap-2">
          {previews.map((file, index) => (
            <div key={index} className="relative">
              <img
                src={file.preview}
                alt={`Preview ${index}`}
                className="w-full h-24 object-cover rounded-lg border-2 border-fog dark:border-inkwell"
              />
              <button
                onClick={() => removePreview(index)}
                className="absolute top-1 right-1 p-0.5 bg-red-600 text-white rounded-full hover:bg-red-700 transition-colors"
                aria-label="Remove image"
              >
                <XMarkIcon className="h-3 w-3" />
              </button>
            </div>
          ))}
        </div>
      ) : (
        <div className="flex flex-col space-y-2">
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors flex-grow flex flex-col items-center justify-center
              ${isDragActive 
                ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-900/50 dark:border-indigo-400' 
                : 'border-fog hover:border-gray-400 dark:border-inkwell dark:hover:border-gray-500'
              }
              ${uploading ? 'opacity-50 cursor-not-allowed' : ''}
            `}
          >
            <input {...getInputProps()} />
            <PhotoIcon className="mx-auto h-10 w-10 text-gray-400 dark:text-slate" />
            <p className="mt-2 text-sm">Drag & drop or click to upload</p>
            <p className="text-xs text-slate dark:text-dark-text-secondary mt-1">Up to 15 images, max 50MB total</p>
          </div>
          <div className="flex items-center">
            <div className="flex-grow border-t border-fog dark:border-inkwell"></div>
            <span className="flex-shrink mx-2 text-xs text-gray-400 dark:text-slate">OR</span>
            <div className="flex-grow border-t border-fog dark:border-inkwell"></div>
          </div>
          <button
            type="button"
            onClick={() => setIsCameraOpen(true)}
            disabled={uploading}
            className="w-full btn btn-secondary flex items-center justify-center"
          >
            <CameraIcon className="h-5 w-5 mr-2" />
            Use Camera
          </button>
        </div>
      )}
      
      {uploading && (
        <div className="w-full bg-gray-200 rounded-full h-2.5 dark:bg-gray-700">
          <div className="bg-blue-600 h-2.5 rounded-full" style={{ width: '50%' }}></div>
        </div>
      )}

      {error && (
        <div className="text-red-700 dark:text-red-400 text-sm bg-red-50 dark:bg-red-900/50 border border-red-200 dark:border-red-500/50 rounded-lg p-2">
          {error}
        </div>
      )}
    </div>
  );
};

export default ImageUpload;