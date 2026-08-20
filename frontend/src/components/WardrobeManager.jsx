import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import useWardrobeStore from '../store/wardrobeStore';
import axios from 'axios';
import ImageUpload from './ImageUpload';
import EditItemModal from './EditItemModal';
import BrandCombobox from './BrandCombobox';
import SkeletonCard from './SkeletonCard';
import { 
  MagnifyingGlassIcon, 
  FunnelIcon, 
  PhotoIcon, 
  PencilIcon, 
  TrashIcon,
  CheckCircleIcon,
  XCircleIcon
} from '@heroicons/react/24/outline';
import FabricCombobox from './FabricCombobox';
import FitCombobox from './FitCombobox';
import PatternCombobox from './PatternCombobox';

const WardrobeManager = () => {
  const navigate = useNavigate();
  const { 
    wardrobe, 
    fetchWardrobe, 
    addClothingItem, 
    updateClothingItem, 
    deleteClothingItem, 
    toggleCleanStatus, 
    loading 
  } = useWardrobeStore();
  
  const [showAddForm, setShowAddForm] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('all');
  const [editingItem, setEditingItem] = useState(null);

  const [newItem, setNewItem] = useState({
    name: '', type: '', color: '', style: '', fit: '', pattern: '', seasons: [],
    brand: '', fabric: '', mood_tags: [], image_url: '',
    purchase_date: '',
    purchase_cost: '',
    care_instructions: { notes: '' },
    wash_temperature: 'cold',
    dry_clean_only: false,
    needs_repair: false,
    repair_notes: '',
    retirement_candidate: false
  });

  const isInitialMount = useRef(true);

  useEffect(() => {
    if (isInitialMount.current) {
      isInitialMount.current = false;
    } else {
      fetchWardrobe(searchTerm, filterType);
    }
  }, [searchTerm, filterType, fetchWardrobe]);

  const submitBrandForReview = async (brandName) => {
    if (!brandName || !brandName.trim()) {
      return;
    }
    try {
      await axios.post('/api/brands', { name: brandName.trim() });
    } catch (error) {
      console.error('Failed to submit brand for review:', error);
    }
  };

  const handleAddItem = async (e) => {
    e.preventDefault();
    await submitBrandForReview(newItem.brand);
    
    const success = await addClothingItem(newItem);
    if (success) {
      setNewItem({
        name: '', type: '', color: '', style: '', seasons: [],
        brand: '', fabric: '', mood_tags: [], image_url: '',
        purchase_date: '',
        purchase_cost: '',
        care_instructions: { notes: '' },
        wash_temperature: 'cold',
        dry_clean_only: false,
        needs_repair: false,
        repair_notes: '',
        retirement_candidate: false
      });
      setShowAddForm(false);
    }
  };

  const handleEditItem = async (itemId, itemData) => {
    await submitBrandForReview(itemData.brand);
    const success = await updateClothingItem(itemId, itemData);
    if (success) {
      setEditingItem(null);
    }
  };

  const handleDeleteItem = async (itemId) => {
    if (window.confirm('Are you sure you want to delete this item? This action cannot be undone.')) {
      await deleteClothingItem(itemId);
    }
  };

  const handleToggleClean = (itemId) => toggleCleanStatus(itemId);
  
  const handleImagesUploaded = (imageUrls) => {
    if (imageUrls.length === 1) {
      setNewItem(prev => ({ ...prev, image_url: imageUrls[0] }));
    } else if (imageUrls.length > 1) {
      navigate('/batch-edit', { state: { imageUrls } });
    }
  };

  const handleSeasonChange = (season) => {
    setNewItem(prev => {
      const currentSeasons = prev.seasons || [];
      const newSeasons = currentSeasons.includes(season)
        ? currentSeasons.filter(s => s !== season)
        : [...currentSeasons, season];
      return { ...prev, seasons: newSeasons };
    });
  };

  const handleMoodTagsChange = (tag) => {
    setNewItem(prev => ({
      ...prev,
      mood_tags: prev.mood_tags.includes(tag)
        ? prev.mood_tags.filter(t => t !== tag)
        : [...prev.mood_tags, tag]
    }));
  };

  const LoadingSkeleton = () => (
    <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
        {[...Array(8)].map((_, index) => <SkeletonCard key={index} />)}
    </div>
  );

  const clothingTypes = [...new Set(wardrobe.map(item => item.type))];
  const moodTags = ['casual', 'formal', 'sporty', 'cozy', 'elegant', 'trendy', 'vintage'];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-4xl font-bold">My Wardrobe</h2>
          <p>{wardrobe.length} items</p>
        </div>
        <div className="flex flex-col sm:flex-row gap-3 w-full sm:w-auto">
          <div className="relative">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400 dark:text-slate" />
            <input
              type="text"
              placeholder="Search items..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10 pr-4 py-2 w-full sm:w-64"
            />
          </div>
          <div className="relative">
            <FunnelIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400 dark:text-slate" />
            <select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
              className="pl-10 pr-8 py-2 appearance-none w-full"
            >
              <option value="all">All Types</option>
              {clothingTypes.map(type => <option key={type} value={type}>{type.charAt(0).toUpperCase() + type.slice(1)}</option>)}
            </select>
          </div>
          <button onClick={() => setShowAddForm(!showAddForm)} className="btn btn-primary add-item-button">
            {showAddForm ? 'Cancel' : 'Add Piece'}
          </button>
        </div>
      </div>

      {showAddForm && (
        <div className="bg-card dark:bg-dark-subtle dark:bg-dark-subtle rounded-lg shadow-lg p-6 border border-fog dark:border-inkwell">
          <h3 className="text-lg font-medium mb-6">Add New Piece</h3>
          <form onSubmit={handleAddItem} className="space-y-6">
            <div>
              <label className="block text-sm font-medium mb-2">Photo</label>
              <ImageUpload onImagesUploaded={handleImagesUploaded} />
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium mb-2">Item Name *</label>
                <input type="text" required value={newItem.name} onChange={(e) => setNewItem({...newItem, name: e.target.value})} className="w-full" placeholder="e.g., Blue Denim Jacket" />
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Type *</label>
                <select required value={newItem.type} onChange={(e) => setNewItem({...newItem, type: e.target.value})} className="w-full">
                  <option value="">Select type</option>
                  <optgroup label="Tops">
                    <option value="shirt">Shirt</option>
                    <option value="blouse">Blouse</option>
                    <option value="t-shirt">T-shirt</option>
                    <option value="polo shirt">Polo Shirt</option>
                    <option value="tank-top">Tank-Top</option>
                    <option value="bodysuit">Bodysuit</option>
                    <option value="crop top">Crop Top</option>
                    <option value="vest">Vest (Sweater Vest)</option>
                    <option value="jumper">Jumper</option>
                  </optgroup>
                  <optgroup label="Bottoms">
                    <option value="pants">Pants</option>
                    <option value="jeans">Jeans</option>
                    <option value="skirt">Skirt</option>
                    <option value="shorts">Shorts</option>
                    <option value="leggings">Leggings</option>
                    <option value="trousers">Trousers</option>
                    <option value="sweatpants / joggers">Sweatpants / Joggers</option>
                    <option value="culottes">Culottes</option>
                  </optgroup>
                  <optgroup label="Outerwear">
                    <option value="jacket">Jacket</option>
                    <option value="coat">Coat</option>
                    <option value="cardigan">Cardigan</option>
                    <option value="blazer">Blazer</option>
                    <option value="vest">Vest (Puffer Vest)</option>
                    <option value="trench coat">Trench Coat</option>
                    <option value="windbreaker">Windbreaker</option>
                    <option value="parka">Parka</option>      
                    <option value="sweater">Sweater</option>
                    <option value="hoodie">Hoodie</option>
                  </optgroup>
                  <optgroup label="One-Pieces">
                    <option value="dress">Dress</option>
                    <option value="jumpsuit">Jumpsuit</option>
                    <option value="romper">Romper</option>
                    <option value="overalls / dungarees">Overalls / Dungarees</option>
                  </optgroup>
                  <optgroup label="Shoes">
                    <option value="shoes">Shoes</option>
                    <option value="sneakers">Sneakers</option>
                    <option value="boots">Boots</option>
                    <option value="heels">Heels</option>
                    <option value="sandals">Sandals</option>
                    <option value="flats">Flats</option>
                    <option value="loafers">Loafers</option>
                    <option value="mules">Mules</option>
                  </optgroup>
                  <optgroup label="Accessories">
                    <option value="hat">Hat</option>
                    <option value="scarf">Scarf</option>
                    <option value="belt">Belt</option>
                    <option value="tie">Tie</option>
                    <option value="handbag / purse">Handbag / Purse</option>
                    <option value="sunglasses">Sunglasses</option>
                    <option value="gloves">Gloves</option>
                    <option value="jewelry">Jewelry</option>
                  </optgroup>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Color *</label>
                <input type="text" required value={newItem.color} onChange={(e) => setNewItem({...newItem, color: e.target.value})} className="w-full" placeholder="e.g., Navy Blue" />
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Style *</label>
                <select required value={newItem.style} onChange={(e) => setNewItem({...newItem, style: e.target.value})} className="w-full">
                  <option value="">Select style</option>
                  <option value="casual">Casual</option><option value="formal">Formal</option><option value="business">Business</option><option value="sporty">Sporty</option><option value="elegant">Elegant</option><option value="bohemian">Bohemian</option><option value="vintage">Vintage</option><option value="trendy">Trendy</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Fit</label>
                <FitCombobox 
                value={newItem.fit} 
                onChange={(selectedValue) => setNewItem({...newItem, fit: selectedValue})} 
                />
              </div> 
              <div>
                <label className="block text-sm font-medium mb-2">Pattern</label>
                <PatternCombobox 
                value={newItem.pattern} 
                onChange={(selectedValue) => setNewItem({...newItem, pattern: selectedValue})} 
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Season</label>
                <div className="grid grid-cols-2 gap-x-6 gap-y-3">
                  {['spring', 'summer', 'fall', 'winter'].map((season) => (
                    <label key={season} className="flex items-center space-x-3 cursor-pointer">
                      <input type="checkbox" checked={newItem.seasons.includes(season)} onChange={() => handleSeasonChange(season)} className="h-4 w-4 rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"/>
                      <span className="text-sm capitalize">{season}</span>
                    </label>
                  ))}
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Brand</label>
                <BrandCombobox
                  value={newItem.brand}
                  onChange={(newValue) => setNewItem({ ...newItem, brand: newValue })}
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">Fabric</label>
                <FabricCombobox 
                value={newItem.fabric} 
                onChange={(selectedValue) => setNewItem({...newItem, fabric: selectedValue})} 
                />
              </div>
            </div>

            <div className="border-t border-fog dark:border-inkwell pt-6 mt-6">
                <h4 className="text-md font-medium mb-4">Purchase & Care Details</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <label className="block text-sm font-medium mb-2">Purchase Date</label>
                        <input type="date" value={newItem.purchase_date} onChange={(e) => setNewItem({...newItem, purchase_date: e.target.value})} className="w-full" />
                    </div>
                    <div>
                        <label className="block text-sm font-medium mb-2">Purchase Cost ($)</label>
                        <input type="number" step="0.01" value={newItem.purchase_cost} onChange={(e) => setNewItem({...newItem, purchase_cost: e.target.value})} className="w-full" placeholder="e.g., 59.99" />
                    </div>
                    <div>
                        <label className="block text-sm font-medium mb-2">Wash Temperature</label>
                        <select value={newItem.wash_temperature} onChange={(e) => setNewItem({...newItem, wash_temperature: e.target.value})} className="w-full">
                            <option value="cold">Cold</option>
                            <option value="warm">Warm</option>
                            <option value="hot">Hot</option>
                        </select>
                    </div>
                    <div className="flex items-center pt-6">
                        <input type="checkbox" id="dry_clean_only_add" checked={newItem.dry_clean_only} onChange={(e) => setNewItem({...newItem, dry_clean_only: e.target.checked})} className="h-4 w-4 rounded" />
                        <label htmlFor="dry_clean_only_add" className="ml-2 block text-sm">Dry Clean Only</label>
                    </div>
                    <div className="md:col-span-2">
                        <label className="block text-sm font-medium mb-2">Care Instructions</label>
                        <input type="text" value={newItem.care_instructions.notes || ''} onChange={(e) => setNewItem({...newItem, care_instructions: {notes: e.target.value}})} className="w-full" placeholder="e.g., Hand wash cold, lay flat to dry" />
                    </div>
                </div>
            </div>

            <div className="border-t border-fog dark:border-inkwell pt-6 mt-6">
                <h4 className="text-md font-medium mb-4">Maintenance</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="flex items-center">
                        <input type="checkbox" id="needs_repair_add" checked={newItem.needs_repair} onChange={(e) => setNewItem({...newItem, needs_repair: e.target.checked})} className="h-4 w-4 rounded" />
                        <label htmlFor="needs_repair_add" className="ml-2 block text-sm">Needs Repair</label>
                    </div>
                    <div className="flex items-center">
                        <input type="checkbox" id="retirement_candidate_add" checked={newItem.retirement_candidate} onChange={(e) => setNewItem({...newItem, retirement_candidate: e.target.checked})} className="h-4 w-4 rounded" />
                        <label htmlFor="retirement_candidate_add" className="ml-2 block text-sm">Retirement Candidate</label>
                    </div>
                    <div className="md:col-span-2">
                        <label className="block text-sm font-medium mb-2">Repair Notes</label>
                        <textarea value={newItem.repair_notes} onChange={(e) => setNewItem({...newItem, repair_notes: e.target.value})} className="w-full" rows="2" placeholder="e.g., Missing a button, small tear on sleeve"></textarea>
                    </div>
                </div>
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Mood Tags</label>
              <div className="flex flex-wrap gap-2">
                {moodTags.map(tag => (
                  <button key={tag} type="button" onClick={() => handleMoodTagsChange(tag)}
                    className={`px-3 py-1 rounded-full text-sm border transition-colors ${
                      newItem.mood_tags.includes(tag)
                        ? 'bg-secondary/10 border-indigo-300 text-indigo-800 dark:bg-indigo-900 dark:text-indigo-300 dark:border-indigo-700'
                        : 'bg-muted border-fog hover:bg-muted dark:bg-inkwell dark:border-inkwell dark:hover:bg-gray-600'
                    }`}>
                    {tag}
                  </button>
                ))}
              </div>
            </div>
            <div className="flex justify-end">
              <button type="submit" disabled={loading} className="btn btn-primary">
                {loading && <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>}
                <span>{loading ? 'Adding...' : 'Add Item'}</span>
              </button>
            </div>
          </form>
        </div>
      )}

      {loading && wardrobe.length === 0 ? <LoadingSkeleton /> : (
        <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
          {wardrobe.map(item => (
            <div key={item.id} className="bg-card dark:bg-dark-subtle dark:bg-dark-subtle rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow group border border-fog dark:border-inkwell">
              <div className="aspect-square bg-muted dark:bg-inkwell relative">
                {item.image_url ? <img src={item.image_url} alt={item.name} className="w-full h-full object-cover" /> : (
                  <div className="w-full h-full flex items-center justify-center text-gray-400 dark:text-slate">
                    <PhotoIcon className="h-16 w-16" />
                  </div>
                )}
                <button onClick={() => handleToggleClean(item.id)}
                  className={`absolute top-2 right-2 px-2 py-1 rounded-full text-xs font-medium transition-all hover:scale-105 ${
                    item.is_clean 
                      ? 'bg-green-100 text-green-800 dark:bg-green-900/50 dark:text-green-300' 
                      : 'bg-destructive/10 text-red-800 dark:bg-red-900/50 dark:text-red-300'
                  }`}
                  title={`Click to mark as ${item.is_clean ? 'dirty' : 'clean'}`}>
                  {item.is_clean ? <><CheckCircleIcon className="h-3 w-3 inline mr-1" />Clean</> : <><XCircleIcon className="h-3 w-3 inline mr-1" />Dirty</>}
                </button>
                <div className="absolute bottom-2 right-2 flex space-x-1 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button onClick={() => setEditingItem(item)} className="p-2 bg-card dark:bg-dark-subtle/80 dark:bg-gray-900/70 backdrop-blur-sm rounded-full shadow-md transition-all hover:scale-105" title="Edit item">
                    <PencilIcon className="h-4 w-4 text-secondary dark:text-secondary" />
                  </button>
                  <button onClick={() => handleDeleteItem(item.id)} className="p-2 bg-card dark:bg-dark-subtle/80 dark:bg-gray-900/70 backdrop-blur-sm rounded-full shadow-md transition-all hover:scale-105" title="Delete item">
                    <TrashIcon className="h-4 w-4 text-destructive dark:text-destructive" />
                  </button>
                </div>
              </div>
              <div className="p-6">
                <h3 className="font-medium mb-1 truncate">{item.name}</h3>
                <p className="text-sm mb-2">{item.type} • {item.color}</p>
                <div className="flex justify-between items-center text-sm">
                  <span>{item.brand || 'No brand'}</span>
                  <span className="capitalize">{item.season}</span>
                </div>
                {item.mood_tags && item.mood_tags.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1">
                    {item.mood_tags.slice(0, 3).map(tag => (
                      <span key={tag} className="px-2 py-1 bg-muted dark:bg-inkwell text-xs rounded-full">
                        {tag}
                      </span>
                    ))}
                    {item.mood_tags.length > 3 && <span className="px-2 py-1 bg-muted dark:bg-inkwell text-xs rounded-full">+{item.mood_tags.length - 3}</span>}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {!loading && wardrobe.length === 0 && (
        <div className="text-center py-12 bg-card dark:bg-dark-subtle dark:bg-dark-subtle rounded-lg border border-fog dark:border-inkwell">
          <PhotoIcon className="mx-auto h-12 w-12 mb-4" />
          <h3 className="text-lg font-medium mb-2">
            {searchTerm || filterType !== 'all' ? 'No matches found.' : 'Your wardrobe is looking a bit sparse.'}
          </h3>
          <p className="mb-4">
            {searchTerm || filterType !== 'all' ? 'Try a different search?' : 'Ready to add your first piece and unlock your style?'}
          </p>
          {!searchTerm && filterType === 'all' && (
            <button onClick={() => setShowAddForm(true)} className="btn btn-primary">
              Add Your First Piece
            </button>
          )}
        </div>
      )}

      {editingItem && (
        <EditItemModal item={editingItem} onClose={() => setEditingItem(null)} onSave={handleEditItem} loading={loading} />
      )}
    </div>
  );
};

export default WardrobeManager;