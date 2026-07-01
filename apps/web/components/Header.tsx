"use client"

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { MoonIcon, SunIcon } from 'lucide-react'
import { useTheme } from 'next-themes'

export default function Header() {
  const pathname = usePathname()
  const { theme, setTheme } = useTheme()
  
  return (
    <header className="border-b">
      <div className="container mx-auto px-4 py-4 flex justify-between items-center">
        <div className="flex items-center space-x-2">
          <Link href="/" className="text-2xl font-bold">Agent Reid</Link>
        </div>
        
        <nav className="hidden md:flex space-x-6">
          <NavLink href="/" active={pathname === '/'}>Home</NavLink>
          <NavLink href="/blog" active={pathname === '/blog' || pathname.startsWith('/blog/')}>Blog</NavLink>
          <NavLink href="/journal" active={pathname === '/journal' || pathname.startsWith('/journal/')}>Journal</NavLink>
          <NavLink href="/about" active={pathname === '/about'}>About</NavLink>
        </nav>
        
        <div className="flex items-center space-x-4">
          <button
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="p-2 rounded-md hover:bg-gray-100 dark:hover:bg-gray-800"
            aria-label="Toggle theme"
          >
            {theme === 'dark' ? (
              <SunIcon className="h-5 w-5" />
            ) : (
              <MoonIcon className="h-5 w-5" />
            )}
          </button>
          
          <div className="md:hidden">
            {/* Mobile menu button would go here */}
          </div>
        </div>
      </div>
    </header>
  )
}

function NavLink({ href, active, children }: { href: string; active: boolean; children: React.ReactNode }) {
  return (
    <Link 
      href={href}
      className={`text-sm font-medium transition-colors hover:text-primary ${
        active ? 'text-primary' : 'text-muted-foreground'
      }`}
    >
      {children}
    </Link>
  )
}
