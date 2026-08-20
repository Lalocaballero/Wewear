import React, { useState, useEffect } from 'react';
import BrandCombobox from './BrandCombobox';
import FitCombobox from './FitCombobox';
import PatternCombobox from './PatternCombobox';
import FabricCombobox from './FabricCombobox';
import ImageUpload from './ImageUpload';

const ClothingItemForm = ({ item, onSave, loading }) => {
  const initializeSeasons = (seasonData) => {
  if (Array.isArray(seasonData)) {
    // Convert every season in the array to lowercase
    return seasonData.map(s => s.toLowerCase());
  }
  if (typeof seasonData === 'string') {
    if (seasonData.toLowerCase() === 'all') {
      return ['spring', 'summer', 'fall', 'winter'];
    }
    return [seasonData.toLowerCase()];
  }
    return [];
  };

  const [formData, setFormData] = useState({
    name: item?.name || '',
    type: item?.type || '',
    color: item?.color || '',
    style: item?.style || '',
    fit: item?.fit || '',
    pattern: item?.pattern || '',
    seasons: initializeSeasons(item?.seasons),
    brand: item?.brand || '',
    fabric: item?.fabric || '',
    condition: item?.condition || 'good',
    is_clean: item?.is_clean ?? true,
    mood_tags: item?.mood_tags || [],
    image_url: item?.image_url || '',
    purchase_date: item?.purchase_date ? item.purchase_date.split('T')[0] : '',
    purchase_cost: item?.purchase_cost || '',
    care_instructions: item?.care_instructions || { notes: '' },
    wash_temperature: item?.wash_temperature || 'cold',
    dry_clean_only: item?.dry_clean_only || false,
    needs_repair: item?.needs_repair || false,
    repair_notes: item?.repair_notes || '',
    retirement_candidate: item?.retirement_candidate || false
  });

  useEffect(() => {
    // This effect ensures the form resets when the item prop changes (e.g., in BatchEdit)
    setFormData({
        name: item?.name || '',
        type: item?.type || '',
        color: item?.color || '',
        style: item?.style || '',
        fit: item?.fit || '',
        pattern: item?.pattern || '',
        seasons: initializeSeasons(item?.seasons),
        brand: item?.brand || '',
        fabric: item?.fabric || '',
        condition: item?.condition || 'good',
        is_clean: item?.is_clean ?? true,
        mood_tags: item?.mood_tags || [],
        image_url: item?.image_url || '',
        purchase_date: item?.purchase_date ? item.purchase_date.split('T')[0] : '',
        purchase_cost: item?.purchase_cost || '',
        care_instructions: item?.care_instructions || { notes: '' },
        wash_temperature: item?.wash_temperature || 'cold',
        dry_clean_only: item?.dry_clean_only || false,
        needs_repair: item?.needs_repair || false,
        repair_notes: item?.repair_notes || '',
        retirement_candidate: item?.retirement_candidate || false
    });
  }, [item]);

  const handleSeasonChange = (season) => {
    setFormData(prev => {
      const currentSeasons = prev.seasons || [];
      const newSeasons = currentSeasons.includes(season)
        ? currentSeasons.filter(s => s !== season)
        : [...currentSeasons, season];
      return { ...prev, seasons: newSeasons };
    });
  };

  const handleImageUpload = (imageUrl) => {
    setFormData(prev => ({ ...prev, image_url: imageUrl }));
  };

  const handleMoodTagsChange = (tag) => {
    setFormData(prev => ({
      ...prev,
      mood_tags: prev.mood_tags.includes(tag)
        ? prev.mood_tags.filter(t => t !== tag)
        : [...prev.mood_tags, tag]
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSave(formData);
  };

  const moodTags = ['casual', 'formal', 'sporty', 'cozy', 'elegant', 'trendy', 'vintage'];

  return (
    <form onSubmit={handleSubmit} className="p-6 space-y-6 overflow-y-auto">
        <ImageUpload
            onImageUploaded={handleImageUpload}
            currentImage={formData.image_url}
        />
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium mb-2">Item Name *</label>
          <input type="text" required value={formData.name} onChange={(e) => setFormData({...formData, name: e.target.value})} className="w-full" />
        </div>
        <div>
          <label className="block text-sm font-medium mb-2">Type *</label>
          <select required value={formData.type} onChange={(e) => setFormData({...formData, type: e.target.value})} className="w-full">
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
          <input type="text" required value={formData.color} onChange={(e) => setFormData({...formData, color: e.target.value})} className="w-full" />
        </div>
        <div>
          <label className="block text-sm font-medium mb-2">Style *</label>
          <select required value={formData.style} onChange={(e) => setFormData({...formData, style: e.target.value})} className="w-full">
            <option value="">Select style</option>
            <option value="casual">Casual</option>
            <option value="formal">Formal</option>
            <option value="business">Business</option>
            <option value="sporty">Sporty</option>
            <option value="elegant">Elegant</option>
            <option value="bohemian">Bohemian</option>
            <option value="vintage">Vintage</option>
            <option value="trendy">Trendy</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium mb-2">Fit</label>
          <FitCombobox value={formData.fit} onChange={(newValue) => setFormData({ ...formData, fit: newValue })} />
        </div>
        <div>
          <label className="block text-sm font-medium mb-2">Pattern</label>
          <PatternCombobox value={formData.pattern} onChange={(newValue) => setFormData({ ...formData, pattern: newValue })} />
        </div>
        <div>
          <label className="block text-sm font-medium mb-2">Season</label>
          <div className="grid grid-cols-2 gap-x-6 gap-y-3">
            {['spring', 'summer', 'fall', 'winter'].map((season) => (
              <label key={season} className="flex items-center space-x-3 cursor-pointer">
                <input type="checkbox" checked={formData.seasons.includes(season)} onChange={() => handleSeasonChange(season)} className="h-4 w-4 rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"/>
                <span className="text-sm capitalize">{season}</span>
              </label>
            ))}
          </div>
        </div>
        <div>
          <label className="block text-sm font-medium mb-2">Brand</label>
          <BrandCombobox value={formData.brand} onChange={(newValue) => setFormData({ ...formData, brand: newValue })}/>
        </div>
        <div>
          <label className="block text-sm font-medium mb-2">Fabric</label>
          <FabricCombobox value={formData.fabric} onChange={(newValue) => setFormData({ ...formData, fabric: newValue })} />
        </div>
        <div>
          <label className="block text-sm font-medium mb-2">Condition</label>
          <select value={formData.condition} onChange={(e) => setFormData({...formData, condition: e.target.value})} className="w-full">
            <option value="excellent">Excellent</option>
            <option value="good">Good</option>
            <option value="fair">Fair</option>
            <option value="poor">Poor</option>
          </select>
        </div>
      </div>
      <div className="border-t border-fog dark:border-inkwell pt-6 mt-6">
        <h4 className="text-md font-medium mb-4">Purchase & Care Details</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
                <label className="block text-sm font-medium mb-2">Purchase Date</label>
                <input type="date" value={formData.purchase_date} onChange={(e) => setFormData({...formData, purchase_date: e.target.value})} className="w-full" />
            </div>
            <div>
                <label className="block text-sm font-medium mb-2">Purchase Cost ($)</label>
                <input type="number" step="0.01" value={formData.purchase_cost} onChange={(e) => setFormData({...formData, purchase_cost: e.target.value})} className="w-full" placeholder="e.g., 59.99" />
            </div>
            <div>
                <label className="block text-sm font-medium mb-2">Wash Temperature</label>
                <select value={formData.wash_temperature} onChange={(e) => setFormData({...formData, wash_temperature: e.target.value})} className="w-full">
                    <option value="cold">Cold</option>
                    <option value="warm">Warm</option>
                    <option value="hot">Hot</option>
                </select>
            </div>
            <div className="flex items-center pt-6">
                <input type="checkbox" id="dry_clean_only_edit" checked={formData.dry_clean_only} onChange={(e) => setFormData({...formData, dry_clean_only: e.target.checked})} className="h-4 w-4 rounded" />
                <label htmlFor="dry_clean_only_edit" className="ml-2 block text-sm">Dry Clean Only</label>
            </div>
            <div className="md:col-span-2">
                <label className="block text-sm font-medium mb-2">Care Instructions</label>
                <input type="text" value={formData.care_instructions.notes || ''} onChange={(e) => setFormData({...formData, care_instructions: {notes: e.target.value}})} className="w-full" placeholder="e.g., Hand wash cold, lay flat to dry" />
            </div>
        </div>
      </div>
      <div className="border-t border-fog dark:border-inkwell pt-6 mt-6">
        <h4 className="text-md font-medium mb-4">Maintenance</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="flex items-center">
                <input type="checkbox" id="needs_repair_edit" checked={formData.needs_repair} onChange={(e) => setFormData({...formData, needs_repair: e.target.checked})} className="h-4 w-4 rounded" />
                <label htmlFor="needs_repair_edit" className="ml-2 block text-sm">Needs Repair</label>
            </div>
            <div className="flex items-center">
                <input type="checkbox" id="retirement_candidate_edit" checked={formData.retirement_candidate} onChange={(e) => setFormData({...formData, retirement_candidate: e.target.checked})} className="h-4 w-4 rounded" />
                <label htmlFor="retirement_candidate_edit" className="ml-2 block text-sm">Retirement Candidate</label>
            </div>
            <div className="md:col-span-2">
                <label className="block text-sm font-medium mb-2">Repair Notes</label>
                <textarea value={formData.repair_notes} onChange={(e) => setFormData({...formData, repair_notes: e.target.value})} className="w-full" rows="2" placeholder="e.g., Missing a button, small tear on sleeve"></textarea>
            </div>
        </div>
      </div>
      <div>
        <label className="flex items-center">
          <input type="checkbox" checked={formData.is_clean} onChange={(e) => setFormData({...formData, is_clean: e.target.checked})}/>
          <span className="ml-2 text-sm">Item is clean</span>
        </label>
      </div>
      <div>
        <label className="block text-sm font-medium mb-2">Mood Tags</label>
        <div className="flex flex-wrap gap-2">
          {moodTags.map(tag => (
            <button key={tag} type="button" onClick={() => handleMoodTagsChange(tag)} className={`px-3 py-1 rounded-full text-sm border transition-colors ${
                formData.mood_tags.includes(tag)
                  ? 'bg-secondary/10 border-indigo-300 text-indigo-800 dark:bg-indigo-900 dark:text-indigo-300 dark:border-indigo-700'
                  : 'bg-muted border-fog hover:bg-muted dark:bg-inkwell dark:border-inkwell dark:hover:bg-gray-600'
              }`}>
              {tag}
            </button>
          ))}
        </div>
      </div>
      <div className="flex justify-end space-x-3 p-6 border-t border-fog dark:border-inkwell">
          <button
            type="submit"
            disabled={loading}
            className="btn btn-primary"
          >
            {loading && <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>}
            <span>{loading ? 'Saving...' : 'Save Changes'}</span>
          </button>
        </div>
    </form>
  );
};

export default ClothingItemForm;
