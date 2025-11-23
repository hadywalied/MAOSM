'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, FolderKanban, ListTodo, Brain, Settings, AlertTriangle } from 'lucide-react';
import { cn } from '@/lib/utils';

const navigation = [
    { name: 'Overview', href: '/', icon: LayoutDashboard },
    { name: 'Plans', href: '/plans', icon: FolderKanban },
    { name: 'Tasks', href: '/tasks', icon: ListTodo },
    { name: 'DLQ', href: '/dlq', icon: AlertTriangle },
    { name: 'Memory', href: '/memory', icon: Brain },
    { name: 'Settings', href: '/settings', icon: Settings },
];

export function Sidebar() {
    const pathname = usePathname();

    return (
        <div className="flex h-full w-64 flex-col bg-gray-900 text-white">
            <div className="flex h-16 items-center px-6">
                <h1 className="text-xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                    MAOSM
                </h1>
            </div>

            <nav className="flex-1 space-y-1 px-3 py-4">
                {navigation.map((item) => {
                    const isActive = pathname === item.href;
                    return (
                        <Link
                            key={item.name}
                            href={item.href}
                            className={cn(
                                'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                                isActive
                                    ? 'bg-gray-800 text-white'
                                    : 'text-gray-400 hover:bg-gray-800 hover:text-white'
                            )}
                        >
                            <item.icon className="h-5 w-5" />
                            {item.name}
                        </Link>
                    );
                })}
            </nav>

            <div className="border-t border-gray-800 p-4">
                <div className="text-xs text-gray-500">
                    Multi-Agent Orchestrator
                    <br />
                    with Semantic Memory
                </div>
            </div>
        </div>
    );
}
