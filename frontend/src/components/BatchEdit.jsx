import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import useWardrobeStore from '../store/wardrobeStore';
import toast from 'react-hot-toast';
import ClothingItemForm from './ClothingItemForm'; 

const BatchEdit = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [imageUrls, setImageUrls] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const { addClothingItem, loading } = useWardrobeStore();

  useEffect(() => {
    if (location.state && location.state.imageUrls) {
      setImageUrls(location.state.imageUrls);
    } else {
      toast.error("No images found for batch editing.");
      navigate('/dashboard');
    }
  }, [location, navigate]);

  const handleSave = async (formData) => {
    const success = await addClothingItem({
      ...formData,
      image_url: imageUrls[currentIndex],
    });

    if (success) {
      if (currentIndex < imageUrls.length - 1) {
        setCurrentIndex(currentIndex + 1);
        toast.success(`Item ${currentIndex + 1} saved! Now editing next item.`);
      } else {
        toast.success("All items have been saved successfully!");
        navigate('/dashboard');
      }
    }
  };

  if (imageUrls.length === 0) {
    return <div>Loading...</div>;
  }

  return (
    <div className="container mx-auto p-4">
      <div className="flex justify-between items-center mb-4">
        <h1 className="text-2xl font-bold">Batch Edit Items ({currentIndex + 1} of {imageUrls.length})</h1>
        <button
            onClick={() => navigate('/dashboard')}
            className="btn btn-secondary"
        >
            Cancel and Return to Wardrobe
        </button>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        <div className="md:col-span-1">
          <h2 className="text-lg font-semibold mb-2">Image Queue</h2>
          <div className="space-y-2">
            {imageUrls.map((url, index) => (
              <div
                key={index}
                className={`flex items-center p-2 rounded-md ${
                  index === currentIndex ? 'bg-blue-100' : 'bg-gray-100'
                }`}
              >
                <img src={url} alt={`Item ${index + 1}`} className="w-16 h-16 object-cover rounded-md mr-4" />
                <span className="font-semibold">Item {index + 1}</span>
                {index < currentIndex && <span className="ml-auto text-green-500">✓ Saved</span>}
              </div>
            ))}
          </div>
        </div>
        <div className="md:col-span-2">
          <img src={imageUrls[currentIndex]} alt={`Current item ${currentIndex + 1}`} className="w-full h-64 object-cover rounded-lg mb-4" />
          <ClothingItemForm 
            onSave={handleSave} 
            loading={loading}
            // Pass a key to force re-render when the index changes
            key={currentIndex}
          />
        </div>
      </div>
    </div>
  );
};

export default BatchEdit;
