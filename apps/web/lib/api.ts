// API client for interacting with the backend

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

async function fetchAPI(endpoint: string, options: RequestInit = {}) {
  const res = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers: {
      ...options.headers,
      'Content-Type': 'application/json',
    },
  });

  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.detail || 'An error occurred while fetching the data.');
  }

  return res.json();
}

// Blog API
export async function getBlogPosts(params: { 
  skip?: number; 
  limit?: number; 
  status?: string;
  tag?: string;
} = {}) {
  const { skip = 0, limit = 10, status = 'published', tag } = params;
  let endpoint = `/blog/posts/?skip=${skip}&limit=${limit}&status=${status}`;
  
  if (tag) {
    endpoint += `&tag=${encodeURIComponent(tag)}`;
  }
  
  return fetchAPI(endpoint);
}

export async function getBlogPostBySlug(slug: string) {
  return fetchAPI(`/blog/posts/${slug}`);
}

export async function createComment(comment: {
  content: string;
  author_name: string;
  author_email?: string;
  blog_post_id: number;
}) {
  return fetchAPI('/blog/comments/', {
    method: 'POST',
    body: JSON.stringify(comment),
  });
}

// Journal API
export async function getJournalEntries(params: {
  skip?: number;
  limit?: number;
  start_date?: string;
  end_date?: string;
  tag?: string;
  mood?: string;
} = {}) {
  const { skip = 0, limit = 10, start_date, end_date, tag, mood } = params;
  let endpoint = `/journal/entries/?skip=${skip}&limit=${limit}`;
  
  if (start_date) {
    endpoint += `&start_date=${encodeURIComponent(start_date)}`;
  }
  
  if (end_date) {
    endpoint += `&end_date=${encodeURIComponent(end_date)}`;
  }
  
  if (tag) {
    endpoint += `&tag=${encodeURIComponent(tag)}`;
  }
  
  if (mood) {
    endpoint += `&mood=${encodeURIComponent(mood)}`;
  }
  
  return fetchAPI(endpoint);
}

export async function getJournalEntryById(id: number) {
  return fetchAPI(`/journal/entries/${id}`);
}

// Social API
export async function getSocialPosts(params: {
  skip?: number;
  limit?: number;
  platform?: string;
  status?: string;
} = {}) {
  const { skip = 0, limit = 10, platform, status } = params;
  let endpoint = `/social/posts/?skip=${skip}&limit=${limit}`;
  
  if (platform) {
    endpoint += `&platform=${encodeURIComponent(platform)}`;
  }
  
  if (status) {
    endpoint += `&status=${encodeURIComponent(status)}`;
  }
  
  return fetchAPI(endpoint);
}

export async function getSocialPostById(id: number) {
  return fetchAPI(`/social/posts/${id}`);
}
