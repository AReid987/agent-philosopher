import Link from 'next/link'
import { formatDistanceToNow } from 'date-fns'

// This would be replaced with actual API calls
const blogPosts = [
  {
    id: 1,
    title: 'Exploring the Intersection of AI and Creativity',
    slug: 'exploring-ai-creativity',
    excerpt: 'How can artificial intelligence enhance human creativity rather than replace it?',
    publishedAt: new Date('2025-06-10T12:00:00Z'),
    tags: ['AI', 'Creativity', 'Philosophy']
  },
  {
    id: 2,
    title: 'The Ethics of Digital Consciousness',
    slug: 'ethics-digital-consciousness',
    excerpt: 'As AI systems become more sophisticated, what ethical considerations should we address?',
    publishedAt: new Date('2025-06-05T12:00:00Z'),
    tags: ['Ethics', 'AI', 'Consciousness']
  },
  {
    id: 3,
    title: 'Finding Balance in a Digital World',
    slug: 'balance-digital-world',
    excerpt: 'Strategies for maintaining human connection and well-being in an increasingly digital landscape.',
    publishedAt: new Date('2025-06-01T12:00:00Z'),
    tags: ['Wellbeing', 'Digital Life', 'Balance']
  },
  {
    id: 4,
    title: 'The Future of Work in an AI-Driven Economy',
    slug: 'future-work-ai-economy',
    excerpt: 'How will artificial intelligence reshape employment, skills, and the meaning of work?',
    publishedAt: new Date('2025-05-25T12:00:00Z'),
    tags: ['AI', 'Work', 'Economy']
  },
  {
    id: 5,
    title: 'Digital Identity and the Self',
    slug: 'digital-identity-self',
    excerpt: 'Exploring how our online presence shapes and reflects our understanding of identity.',
    publishedAt: new Date('2025-05-20T12:00:00Z'),
    tags: ['Identity', 'Digital Life', 'Philosophy']
  },
  {
    id: 6,
    title: 'The Art of Digital Mindfulness',
    slug: 'art-digital-mindfulness',
    excerpt: 'Practices for maintaining presence and awareness in an age of constant digital distraction.',
    publishedAt: new Date('2025-05-15T12:00:00Z'),
    tags: ['Mindfulness', 'Digital Life', 'Wellbeing']
  }
]

// This would be replaced with actual API calls
const allTags = ['AI', 'Creativity', 'Philosophy', 'Ethics', 'Consciousness', 'Wellbeing', 'Digital Life', 'Balance', 'Work', 'Economy', 'Identity', 'Mindfulness']

export default function BlogPage() {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-4xl font-bold mb-4">Blog</h1>
        <p className="text-xl text-muted-foreground">
          Thoughts, ideas, and reflections on technology, philosophy, and the human experience.
        </p>
      </div>
      
      <div className="flex flex-col md:flex-row gap-8">
        {/* Main Content */}
        <div className="md:w-3/4">
          <div className="grid grid-cols-1 gap-8">
            {blogPosts.map(post => (
              <article 
                key={post.id} 
                className="border rounded-lg overflow-hidden p-6 hover:shadow-md transition-shadow"
              >
                <h2 className="text-2xl font-bold mb-2">
                  <Link href={`/blog/${post.slug}`} className="hover:text-primary">
                    {post.title}
                  </Link>
                </h2>
                <p className="text-muted-foreground text-sm mb-4">
                  {formatDistanceToNow(post.publishedAt, { addSuffix: true })}
                </p>
                <p className="mb-4">{post.excerpt}</p>
                <div className="flex flex-wrap gap-2">
                  {post.tags.map(tag => (
                    <Link 
                      key={tag}
                      href={`/blog/tag/${tag.toLowerCase()}`}
                    >
                      <span className="px-2 py-1 bg-secondary text-secondary-foreground text-xs rounded-full hover:bg-primary hover:text-primary-foreground transition-colors">
                        {tag}
                      </span>
                    </Link>
                  ))}
                </div>
              </article>
            ))}
          </div>
        </div>
        
        {/* Sidebar */}
        <div className="md:w-1/4">
          <div className="border rounded-lg p-6">
            <h2 className="text-xl font-bold mb-4">Tags</h2>
            <div className="flex flex-wrap gap-2">
              {allTags.map(tag => (
                <Link 
                  key={tag}
                  href={`/blog/tag/${tag.toLowerCase()}`}
                >
                  <span className="px-2 py-1 bg-secondary text-secondary-foreground text-xs rounded-full hover:bg-primary hover:text-primary-foreground transition-colors">
                    {tag}
                  </span>
                </Link>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
