/**
 * Alchemy API Integration Utility
 * Handles blockchain data monitoring and integration
 */

const ALCHEMY_API_KEY = process.env.ALCHEMY_API_KEY;
const ALCHEMY_NETWORK = process.env.ALCHEMY_API_NETWORK || 'eth-mainnet';

interface AlchemyConfig {
  apiKey: string;
  network: string;
  baseUrl: string;
}

class AlchemyService {
  private config: AlchemyConfig;

  constructor(apiKey: string = ALCHEMY_API_KEY || '', network: string = ALCHEMY_NETWORK) {
    if (!apiKey) {
      console.warn('Alchemy API key not configured. Some features will be unavailable.');
    }

    this.config = {
      apiKey,
      network,
      baseUrl: `https://${network}.g.alchemy.com/v2`,
    };
  }

  /**
   * Make a JSON-RPC call to Alchemy
   */
  async call<T = any>(method: string, params: any[] = []): Promise<T> {
    if (!this.config.apiKey) {
      throw new Error('Alchemy API key not configured');
    }

    try {
      const response = await fetch(`${this.config.baseUrl}/${this.config.apiKey}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          jsonrpc: '2.0',
          id: 1,
          method,
          params,
        }),
      });

      if (!response.ok) {
        throw new Error(`Alchemy API error: ${response.statusText}`);
      }

      const data = await response.json();

      if (data.error) {
        throw new Error(`Alchemy API error: ${data.error.message}`);
      }

      return data.result as T;
    } catch (error) {
      console.error(`Alchemy API call failed for method ${method}:`, error);
      throw error;
    }
  }

  /**
   * Get ETH balance for an address
   */
  async getBalance(address: string): Promise<string> {
    return this.call('eth_getBalance', [address, 'latest']);
  }

  /**
   * Get block number
   */
  async getBlockNumber(): Promise<string> {
    return this.call('eth_blockNumber', []);
  }

  /**
   * Get transaction count for an address
   */
  async getTransactionCount(address: string): Promise<string> {
    return this.call('eth_getTransactionCount', [address, 'latest']);
  }

  /**
   * Get current gas price
   */
  async getGasPrice(): Promise<string> {
    return this.call('eth_gasPrice', []);
  }

  /**
   * Check if Alchemy is configured and accessible
   */
  async isHealthy(): Promise<boolean> {
    try {
      const blockNumber = await this.getBlockNumber();
      return !!blockNumber;
    } catch {
      return false;
    }
  }
}

export const alchemyService = new AlchemyService();
