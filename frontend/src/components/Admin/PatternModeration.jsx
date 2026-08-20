import React, { useEffect, useState, useCallback } from 'react';
import useWardrobeStore, { API_BASE } from '../../store/wardrobeStore';
import toast from 'react-hot-toast';
import { format } from 'date-fns';

const PatternModeration = () => {
    const [pendingPatterns, setPendingPatterns] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const { fetchApi } = useWardrobeStore();

    const fetchPendingPatterns = useCallback(async () => {
        setLoading(true);
        try {
            const data = await fetchApi(`${API_BASE}/admin/patterns/pending`);
            setPendingPatterns(data);
        } catch (err) {
            setError(err.message);
            toast.error('Failed to fetch pending patterns.');
        } finally {
            setLoading(false);
        }
    }, [fetchApi]);

    useEffect(() => {
        fetchPendingPatterns();
    }, [fetchPendingPatterns]);

    const handleApprove = async (patternId) => {
        try {
            await fetchApi(`${API_BASE}/admin/patterns/${patternId}`, {
                method: 'PATCH',
                body: JSON.stringify({ is_approved: true }),
            });
            toast.success('Pattern approved successfully.');
            fetchPendingPatterns(); // Refresh the list
        } catch (err) {
            toast.error('Failed to approve pattern.');
        }
    };

    const handleReject = async (patternId) => {
        if (window.confirm('Are you sure you want to reject and delete this pattern submission?')) {
            try {
                await fetchApi(`${API_BASE}/admin/patterns/${patternId}`, {
                    method: 'DELETE',
                });
                toast.success('Pattern submission rejected.');
                fetchPendingPatterns(); // Refresh the list
            } catch (err) {
                toast.error('Failed to reject pattern.');
            }
        }
    };

    if (loading) return (
        <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-blue-500"></div>
        </div>
    );

    if (error) return (
        <div className="bg-destructive/10 border border-red-400 text-red-700 px-4 py-3 rounded relative" role="alert">
            <strong className="font-bold">Error:</strong>
            <span className="block sm:inline"> {error}</span>
        </div>
    );

    return (
        <div>
            {pendingPatterns.length === 0 ? (
                <p>No new pattern submissions to review.</p>
            ) : (
                <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-background">
                            <tr>
                                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-slate uppercase tracking-wider">Pattern Name</th>
                                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-slate uppercase tracking-wider">Submitted At</th>
                                <th scope="col" className="relative px-6 py-3">
                                    <span className="sr-only">Actions</span>
                                </th>
                            </tr>
                        </thead>
                        <tbody className="bg-card dark:bg-dark-subtle divide-y divide-gray-200">
                            {pendingPatterns.map(pattern => (
                                <tr key={pattern.id} className="hover:bg-background">
                                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-foreground">{pattern.name}</td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate">
                                        {format(new Date(pattern.created_at), 'PPP p')}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium space-x-2">
                                        <button onClick={() => handleApprove(pattern.id)} className="text-green-600 hover:text-green-900">Approve</button>
                                        <button onClick={() => handleReject(pattern.id)} className="text-destructive hover:text-red-900">Reject</button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
};

export default PatternModeration;