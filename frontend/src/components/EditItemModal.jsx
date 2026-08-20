import React from 'react';
import { XMarkIcon } from '@heroicons/react/24/outline';
import ClothingItemForm from './ClothingItemForm';

const EditItemModal = ({ item, onClose, onSave, loading }) => {
  if (!item) return null;

  const handleSave = (formData) => {
    onSave(item.id, formData);
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-60 flex items-center justify-center p-4 z-50">
      <div className="bg-card dark:bg-dark-subtle dark:bg-dark-subtle rounded-lg max-w-2xl w-full max-h-[90vh] flex flex-col">
        <div className="flex justify-between items-center p-6 border-b border-fog dark:border-inkwell">
          <h2 className="text-xl font-semibold">Edit Item</h2>
          <button onClick={onClose} className="p-1 rounded-full hover:bg-muted dark:hover:bg-inkwell">
            <XMarkIcon className="h-6 w-6" />
          </button>
        </div>
        <ClothingItemForm item={item} onSave={handleSave} loading={loading} />
      </div>
    </div>
  );
};

export default EditItemModal;