'use client';

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Brain, Search, Database, FileText, Lightbulb } from 'lucide-react';

export default function MemoryPage() {
    const [searchQuery, setSearchQuery] = useState('');
    const [selectedCollection, setSelectedCollection] = useState('all');
    const [hasSearched, setHasSearched] = useState(false);

    const { data: searchResults, isLoading, refetch } = useQuery({
        queryKey: ['memory-search', searchQuery, selectedCollection],
        queryFn: () => api.searchMemory(
            searchQuery,
            selectedCollection === 'all' ? undefined : selectedCollection,
            10
        ),
        enabled: false, // Manual trigger only
    });

    const handleSearch = (e: React.FormEvent) => {
        e.preventDefault();
        if (searchQuery.trim()) {
            setHasSearched(true);
            refetch();
        }
    };

    const collections = [
        { id: 'all', name: 'All Collections', icon: Database, color: 'text-purple-400' },
        { id: 'knowledge', name: 'Knowledge', icon: FileText, color: 'text-blue-400', description: 'Ingested documents and knowledge base' },
        { id: 'episodic_memory_index', name: 'Episodic Memory', icon: Brain, color: 'text-green-400', description: 'Task execution logs and experiences' },
        { id: 'semantic_notes_index', name: 'Semantic Notes', icon: Lightbulb, color: 'text-yellow-400', description: 'High-level project summaries' },
    ];

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <div className="flex items-center gap-3 mb-2">
                    <div className="p-2 bg-purple-500/10 rounded-lg border border-purple-500/20">
                        <Brain className="h-6 w-6 text-purple-400" />
                    </div>
                    <h1 className="text-3xl font-bold">Memory Browser</h1>
                </div>
                <p className="text-gray-400">Search across knowledge base, episodic memory, and semantic notes</p>
            </div>

            {/* Collections Overview */}
            <div className="grid gap-4 md:grid-cols-3">
                {collections.slice(1).map((collection) => {
                    const Icon = collection.icon;
                    return (
                        <Card key={collection.id}>
                            <CardHeader className="pb-3">
                                <div className="flex items-center gap-2">
                                    <Icon className={`h-5 w-5 ${collection.color}`} />
                                    <CardTitle className="text-sm">{collection.name}</CardTitle>
                                </div>
                            </CardHeader>
                            <CardContent>
                                <p className="text-xs text-gray-400">{collection.description}</p>
                            </CardContent>
                        </Card>
                    );
                })}
            </div>

            {/* Search Interface */}
            <Card>
                <CardHeader>
                    <CardTitle>Search Memory</CardTitle>
                    <CardDescription>
                        Semantic search across all memory collections using vector similarity
                    </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                    <form onSubmit={handleSearch} className="space-y-4">
                        {/* Search Input */}
                        <div className="flex gap-3">
                            <div className="flex-1 relative">
                                <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
                                <input
                                    type="text"
                                    placeholder="Search for knowledge, past experiences, or project summaries..."
                                    value={searchQuery}
                                    onChange={(e) => setSearchQuery(e.target.value)}
                                    className="w-full pl-10 pr-4 py-3 bg-gray-900 border border-gray-800 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-purple-500"
                                />
                            </div>
                            <button
                                type="submit"
                                disabled={!searchQuery.trim() || isLoading}
                                className="px-6 py-3 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white rounded-lg transition-colors font-medium"
                            >
                                {isLoading ? 'Searching...' : 'Search'}
                            </button>
                        </div>

                        {/* Collection Filter */}
                        <div className="flex items-center gap-3">
                            <span className="text-sm text-gray-400">Filter by collection:</span>
                            <div className="flex gap-2">
                                {collections.map((collection) => {
                                    const Icon = collection.icon;
                                    return (
                                        <button
                                            key={collection.id}
                                            type="button"
                                            onClick={() => setSelectedCollection(collection.id)}
                                            className={`flex items-center gap-2 px-3 py-1.5 rounded-lg border text-sm transition-colors ${selectedCollection === collection.id
                                                    ? 'bg-purple-500/20 border-purple-500/50 text-purple-400'
                                                    : 'border-gray-800 text-gray-400 hover:border-gray-700'
                                                }`}
                                        >
                                            <Icon className="h-4 w-4" />
                                            {collection.name}
                                        </button>
                                    );
                                })}
                            </div>
                        </div>
                    </form>
                </CardContent>
            </Card>

            {/* Search Results */}
            {hasSearched && (
                <Card>
                    <CardHeader>
                        <CardTitle>Search Results</CardTitle>
                        <CardDescription>
                            {isLoading ? 'Searching...' : `Results for "${searchQuery}"`}
                        </CardDescription>
                    </CardHeader>
                    <CardContent>
                        {isLoading ? (
                            <div className="text-center py-12">
                                <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-purple-500 border-r-transparent"></div>
                                <p className="text-gray-400 mt-4">Searching memory...</p>
                            </div>
                        ) : searchResults?.results?.length === 0 ? (
                            <div className="text-center py-12">
                                <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-800 rounded-full mb-4">
                                    <Search className="h-8 w-8 text-gray-500" />
                                </div>
                                <p className="text-gray-400 font-medium">No results found</p>
                                <p className="text-gray-500 text-sm mt-1">
                                    Try a different search query or collection filter
                                </p>
                            </div>
                        ) : (
                            <div className="space-y-3">
                                {searchResults?.results?.map((result, index) => {
                                    // Collection icon and color
                                    const collectionConfig = {
                                        knowledge: { icon: FileText, color: 'text-blue-400', bg: 'bg-blue-500/10', border: 'border-blue-500/20' },
                                        episodic_memory_index: { icon: Brain, color: 'text-green-400', bg: 'bg-green-500/10', border: 'border-green-500/20' },
                                        semantic_notes_index: { icon: Lightbulb, color: 'text-yellow-400', bg: 'bg-yellow-500/10', border: 'border-yellow-500/20' },
                                        plan_index: { icon: Database, color: 'text-purple-400', bg: 'bg-purple-500/10', border: 'border-purple-500/20' },
                                    };

                                    const config = collectionConfig[result.collection as keyof typeof collectionConfig] || collectionConfig.knowledge;
                                    const Icon = config.icon;

                                    return (
                                        <div
                                            key={index}
                                            className={`p-4 rounded-lg border ${config.border} ${config.bg}`}
                                        >
                                            <div className="flex items-start gap-3">
                                                <div className={`p-2 rounded-lg ${config.bg} border ${config.border}`}>
                                                    <Icon className={`h-4 w-4 ${config.color}`} />
                                                </div>
                                                <div className="flex-1 min-w-0">
                                                    <div className="flex items-center gap-2 mb-2">
                                                        <span className={`text-xs font-medium ${config.color}`}>
                                                            {result.collection.replace('_', ' ').replace('index', '').trim()}
                                                        </span>
                                                        <span className="text-xs text-gray-500">
                                                            Score: {(result.score * 100).toFixed(1)}%
                                                        </span>
                                                    </div>
                                                    <p className="text-sm text-gray-300 leading-relaxed">
                                                        {result.content}
                                                    </p>
                                                    {Object.keys(result.metadata).length > 0 && (
                                                        <details className="mt-2">
                                                            <summary className="text-xs text-gray-500 cursor-pointer hover:text-gray-400">
                                                                View metadata
                                                            </summary>
                                                            <pre className="text-xs text-gray-400 mt-2 bg-gray-900 p-2 rounded overflow-x-auto">
                                                                {JSON.stringify(result.metadata, null, 2)}
                                                            </pre>
                                                        </details>
                                                    )}
                                                </div>
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>
                        )}
                    </CardContent>
                </Card>
            )}

            {/* Usage Guide */}
            <Card className="border-blue-500/20 bg-blue-500/5">
                <CardHeader>
                    <CardTitle className="text-blue-400">How Memory Search Works</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3 text-sm text-gray-300">
                    <p>
                        The MAOSM system uses <strong>vector embeddings</strong> and <strong>semantic search</strong> to
                        find relevant information across all memory collections.
                    </p>

                    <div className="space-y-2">
                        <h4 className="font-medium text-white">Collections:</h4>
                        <ul className="list-disc list-inside space-y-1 text-gray-400">
                            <li><strong className="text-blue-400">Knowledge</strong> - Documents you've ingested for context</li>
                            <li><strong className="text-green-400">Episodic Memory</strong> - Logs from task executions</li>
                            <li><strong className="text-yellow-400">Semantic Notes</strong> - High-level project summaries</li>
                        </ul>
                    </div>

                    <div className="mt-4 p-3 bg-gray-900 rounded border border-gray-800">
                        <h4 className="font-medium text-white mb-2">Example Searches:</h4>
                        <div className="space-y-1 text-xs font-mono text-gray-400">
                            <div>"database schema design"</div>
                            <div>"authentication implementation"</div>
                            <div>"API endpoint errors"</div>
                        </div>
                    </div>
                </CardContent>
            </Card>
        </div>
    );
}
