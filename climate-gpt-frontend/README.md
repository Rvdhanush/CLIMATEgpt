# ClimateGPT Frontend

A beautiful, modern React.js + TailwindCSS frontend for ClimateGPT - AI-powered climate insights.

## Features

- 🎨 **Modern UI/UX** - Clean, responsive design with TailwindCSS
- 🧠 **AI-Powered Analysis** - Intelligent query processing and response generation
- 📊 **Data Visualization** - Interactive charts and graphs using Recharts
- 🌍 **Location-Specific Data** - Real-time climate data for cities worldwide
- ⚡ **Real-time Updates** - Live data from multiple climate sources
- 📱 **Responsive Design** - Works perfectly on desktop, tablet, and mobile
- 🎭 **Smooth Animations** - Framer Motion powered transitions

## Tech Stack

- **React 18** with TypeScript
- **TailwindCSS** for styling
- **Framer Motion** for animations
- **Recharts** for data visualization
- **Lucide React** for icons
- **Axios** for API calls

## Quick Start

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Start the development server:**
   ```bash
   npm start
   ```

3. **Open your browser:**
   Navigate to `http://localhost:3000`

## Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run tests
- `npm run eject` - Eject from Create React App

## API Integration

The frontend connects to the ClimateGPT FastAPI backend running on `http://localhost:8000`. Make sure the backend is running before starting the frontend.

## Components

- **Header** - Navigation and system status
- **QueryInput** - Smart query input with suggestions and history
- **ResponseDisplay** - AI response display with analysis
- **DataVisualization** - Interactive charts and data visualization

## Styling

The app uses TailwindCSS with custom components:
- `.glass-effect` - Glass morphism styling
- `.gradient-text` - Gradient text effects
- `.climate-card` - Card components with hover effects

## Environment Variables

Create a `.env` file in the root directory:

```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_VERSION=1.0.0
```

## Deployment

1. **Build the app:**
   ```bash
   npm run build
   ```

2. **Serve the build folder:**
   ```bash
   npx serve -s build
   ```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details.