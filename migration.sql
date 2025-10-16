ALTER TABLE public.pereval_added
ADD COLUMN IF NOT EXISTS status VARCHAR(20) NOT NULL DEFAULT 'new'
CHECK (status IN ('new', 'pending', 'accepted', 'rejected'));
