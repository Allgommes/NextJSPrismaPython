/**
 * Flask API Client Utility
 * Handles communication with the Flask backend
 */

const FLASK_API_URL = process.env.NEXT_PUBLIC_FLASK_API_URL || 'http://localhost:5000';

interface FlaskResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
}

class FlaskClient {
  private baseUrl: string;

  constructor(baseUrl: string = FLASK_API_URL) {
    this.baseUrl = baseUrl;
  }

  /**
   * Make a GET request to Flask API
   */
  async get<T>(path: string): Promise<T> {
    try {
      const response = await fetch(`${this.baseUrl}${path}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`Flask API error: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`Flask GET ${path} failed:`, error);
      throw error;
    }
  }

  /**
   * Make a POST request to Flask API
   */
  async post<T>(path: string, data: any): Promise<T> {
    try {
      const response = await fetch(`${this.baseUrl}${path}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });

      if (!response.ok) {
        throw new Error(`Flask API error: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`Flask POST ${path} failed:`, error);
      throw error;
    }
  }

  /**
   * Check health of Flask API
   */
  async health(): Promise<boolean> {
    try {
      const response = await this.get('/health');
      return response.status === 'healthy';
    } catch {
      return false;
    }
  }

  /**
   * Trigger presentation generation
   */
  async generatePresentation(presentationId: number) {
    return this.post('/generate', { presentation_id: presentationId });
  }

  /**
   * Get presentation status
   */
  async getPresentationStatus(presentationId: number) {
    return this.get(`/presentations/${presentationId}/status`);
  }

  /**
   * Create a presentation
   */
  async createPresentation(userId: number, title: string) {
    return this.post('/presentations', { user_id: userId, title });
  }

  /**
   * Add slide content
   */
  async addSlideContent(
    presentationId: number,
    slideNumber: number,
    header: string,
    bodyText: string
  ) {
    return this.post(`/presentations/${presentationId}/slides`, {
      slide_number: slideNumber,
      header,
      body_text: bodyText,
    });
  }
}

export const flaskClient = new FlaskClient();
