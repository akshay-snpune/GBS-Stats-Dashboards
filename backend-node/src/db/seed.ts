/**
 * Database seeder - Load test data
 */

import { readFileSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';
import { prisma } from './client.js';
import { StatisticRepository } from './repository.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

async function seed() {
  console.log('Loading test data...');

  try {
    // Read sample data
    const sampleDataPath = join(__dirname, '../../../sample_data.json');
    const sampleData = JSON.parse(readFileSync(sampleDataPath, 'utf-8'));

    if (!sampleData.statistics || !Array.isArray(sampleData.statistics)) {
      throw new Error('Invalid sample data format');
    }

    // Clear existing data
    console.log('Clearing existing statistics...');
    await prisma.statistic.deleteMany({});

    // Insert test data
    const { successful, failed } = await StatisticRepository.createStatistics(
      sampleData.statistics
    );

    console.log(`✓ Loaded ${successful} statistics (${failed} failed)`);
    console.log('✓ Database seeded successfully');

    // Show summary
    const stats = await prisma.statistic.findMany({
      select: { sourceApp: true },
    });

    const appCounts: Record<string, number> = {};
    stats.forEach((stat: { sourceApp: string }) => {
      appCounts[stat.sourceApp] = (appCounts[stat.sourceApp] || 0) + 1;
    });

    console.log('\nStatistics by application:');
    Object.entries(appCounts)
      .sort(([a], [b]) => a.localeCompare(b))
      .forEach(([app, count]) => {
        console.log(`  ${app}: ${count} stats`);
      });

  } catch (error) {
    console.error('✗ Seeding failed:', error);
    throw error;
  } finally {
    await prisma.$disconnect();
  }
}

seed();
