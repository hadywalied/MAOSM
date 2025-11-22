'use client';

import { usePathname } from 'next/navigation';

export function Header() {
    const pathname = usePathname();

    const getPageTitle = () => {
        if (pathname === '/') return 'Overview';
        if (pathname.startsWith('/plans')) return 'Plans';
        if (pathname.startsWith('/tasks')) return 'Tasks';
        if (pathname.startsWith('/memory')) return 'Memory';
        if (pathname.startsWith('/system')) return 'System';
        return 'Dashboard';
    };

    return (
        <header className="border-b border-gray-800 bg-gray-950">
            <div className="flex h-16 items-center px-6">
                <h2 className="text-2xl font-semibold text-white">{getPageTitle()}</h2>
            </div>
        </header>
    );
}
