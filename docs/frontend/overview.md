# Frontend Overview

## Coming Soon

Frontend documentation is under development.

## Quick Start

The Cognitiva frontend is built with Next.js 14 and provides a modern UI for interacting with the research API.

### Running the Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000)

## Technology Stack

- **Framework:** Next.js 14 (App Router)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **UI Components:** Custom components

## Project Structure

```
frontend/
├── app/
│   ├── page.tsx         # Main page
│   ├── layout.tsx       # Root layout
│   └── globals.css      # Global styles
├── public/              # Static assets
├── package.json         # Dependencies
└── tsconfig.json        # TypeScript config
```

## API Integration

The frontend communicates with the backend API at `http://localhost:8000`:

```typescript
const response = await fetch("http://localhost:8000/message", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    message: userMessage,
    context: options,
  }),
});
```

## Development

### Environment Variables

Create `.env.local`:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Available Scripts

```bash
# Development server
npm run dev

# Production build
npm run build

# Start production server
npm start

# Linting
npm run lint
```

## Contributing

See [Contributing Guide](../contributing.md) for guidelines on contributing to the frontend.

## Next Steps

- [Backend API Reference](../backend/api.md) - Understand the API
- [Contributing Guide](../contributing.md) - Contribute to development
