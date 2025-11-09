/**
 * AI Tech Stack Advisor - Frontend JavaScript
 *
 * This file handles:
 * - Form submission
 * - API calls to backend
 * - Rendering results
 * - UI state management
 */

// ============================================================================
// CONFIGURATION
// ============================================================================

const API_BASE_URL = 'http://localhost:8000';  // FastAPI backend URL

// ============================================================================
// DOM ELEMENTS
// ============================================================================

const submitBtn = document.getElementById('submitBtn');
const assessmentForm = document.getElementById('assessmentForm');
const ideaForm = document.getElementById('ideaForm');
const inputSection = document.getElementById('inputSection');
const loadingSection = document.getElementById('loadingSection');
const resultsSection = document.getElementById('resultsSection');

// ============================================================================
// EVENT LISTENERS
// ============================================================================

// Submit button click
submitBtn.addEventListener('click', handleSubmit);

// Allow Enter key in textarea but not form submission
document.querySelector('textarea[name="description"]').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSubmit();
    }
});

// ============================================================================
// MAIN FUNCTIONS
// ============================================================================

/**
 * Handle form submission
 */
async function handleSubmit(e) {
    if (e) e.preventDefault();

    // Validate forms
    if (!assessmentForm.checkValidity() || !ideaForm.checkValidity()) {
        // Show validation errors
        assessmentForm.reportValidity();
        ideaForm.reportValidity();
        return;
    }

    // Collect form data
    const userRequest = collectFormData();

    // Log for debugging
    console.log('Submitting request:', userRequest);

    // Show loading state
    showLoading();

    try {
        // Call API
        const recommendation = await getRecommendation(userRequest);

        // Show results
        showResults(recommendation);

    } catch (error) {
        console.error('Error:', error);
        showError(error.message);
    }
}

/**
 * Collect data from both forms
 */
function collectFormData() {
    // Skill assessment data
    const assessmentData = new FormData(assessmentForm);
    const skillAssessment = {
        programming_experience: assessmentData.get('programming_experience'),
        web_dev_experience: assessmentData.get('web_dev_experience'),
        budget_comfort: assessmentData.get('budget_comfort'),
        time_to_build: assessmentData.get('time_to_build'),
        learning_preference: assessmentData.get('learning_preference')
    };

    // Product idea data
    const ideaData = new FormData(ideaForm);
    const productIdea = {
        description: ideaData.get('description'),
        target_platform: ideaData.get('target_platform')
    };

    return {
        skill_assessment: skillAssessment,
        product_idea: productIdea
    };
}

/**
 * Call backend API to get recommendation
 */
async function getRecommendation(userRequest) {
    const response = await fetch(`${API_BASE_URL}/api/recommend`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(userRequest)
    });

    if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to get recommendation');
    }

    const result = await response.json();

    if (!result.success) {
        throw new Error(result.error || 'Unknown error occurred');
    }

    return result.data;
}

// ============================================================================
// UI STATE MANAGEMENT
// ============================================================================

/**
 * Show loading state
 */
function showLoading() {
    inputSection.classList.add('hidden');
    loadingSection.classList.remove('hidden');
    resultsSection.classList.add('hidden');

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

/**
 * Show results
 */
function showResults(recommendation) {
    inputSection.classList.add('hidden');
    loadingSection.classList.add('hidden');
    resultsSection.classList.remove('hidden');

    // Render the recommendation
    renderRecommendation(recommendation);

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

/**
 * Show error message
 */
function showError(errorMessage) {
    inputSection.classList.remove('hidden');
    loadingSection.classList.add('hidden');
    resultsSection.classList.add('hidden');

    // Create error alert
    const errorAlert = document.createElement('div');
    errorAlert.className = 'alert-error p-4 rounded-lg mb-6';
    errorAlert.innerHTML = `
        <div class="flex items-center">
            <i class="fas fa-exclamation-circle text-xl mr-3"></i>
            <div>
                <h4 class="font-bold">Error</h4>
                <p class="text-sm">${errorMessage}</p>
                <p class="text-xs mt-1">Please check your .env configuration and try again.</p>
            </div>
        </div>
    `;

    // Insert at the top of input section
    inputSection.insertBefore(errorAlert, inputSection.firstChild);

    // Remove after 10 seconds
    setTimeout(() => errorAlert.remove(), 10000);

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ============================================================================
// RENDER FUNCTIONS
// ============================================================================

/**
 * Render the complete recommendation
 */
function renderRecommendation(rec) {
    const html = `
        <!-- Success Header -->
        <div class="bg-gradient-to-r from-green-500 to-blue-500 text-white rounded-lg shadow-lg p-8 text-center">
            <div class="text-6xl mb-4">🎉</div>
            <h2 class="text-3xl font-bold mb-2">Your Tech Stack is Ready!</h2>
            <p class="text-green-100">Our AI agents have analyzed your needs and created a personalized roadmap</p>
        </div>

        <!-- Cost Overview Card -->
        ${renderCostOverview(rec)}

        <!-- Recommended Tech Stack -->
        ${renderTechStack(rec)}

        <!-- Implementation Roadmap -->
        ${renderRoadmap(rec)}

        <!-- Learning Resources -->
        ${renderLearningResources(rec)}

        <!-- Detailed Cost Breakdown -->
        ${renderDetailedCosts(rec)}

        <!-- Actions -->
        <div class="bg-white rounded-lg shadow-md p-6 text-center">
            <h3 class="text-xl font-bold text-gray-800 mb-4">Ready to build?</h3>
            <div class="flex flex-wrap justify-center gap-4">
                <button onclick="window.print()" class="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg">
                    <i class="fas fa-print mr-2"></i>Save as PDF
                </button>
                <button onclick="location.reload()" class="bg-gray-600 hover:bg-gray-700 text-white px-6 py-2 rounded-lg">
                    <i class="fas fa-redo mr-2"></i>Start Over
                </button>
                <button onclick="shareResults()" class="bg-purple-600 hover:bg-purple-700 text-white px-6 py-2 rounded-lg">
                    <i class="fas fa-share-alt mr-2"></i>Share Results
                </button>
            </div>
        </div>
    `;

    resultsSection.innerHTML = html;
}

/**
 * Render cost overview card
 */
function renderCostOverview(rec) {
    return `
        <div class="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-500">
            <h3 class="text-xl font-bold text-gray-800 mb-4">
                <i class="fas fa-dollar-sign text-green-500"></i>
                Cost Overview
            </h3>
            <div class="grid md:grid-cols-2 gap-6">
                <div class="text-center p-4 bg-green-50 rounded-lg">
                    <div class="text-4xl font-bold text-green-600">$${rec.total_monthly_cost.toFixed(2)}</div>
                    <div class="text-gray-600 mt-1">per month</div>
                </div>
                <div class="text-center p-4 bg-blue-50 rounded-lg">
                    <div class="text-4xl font-bold text-blue-600">$${rec.total_annual_cost.toFixed(2)}</div>
                    <div class="text-gray-600 mt-1">per year</div>
                </div>
            </div>
            <div class="mt-4 text-sm text-gray-600">
                <i class="fas fa-info-circle text-blue-500"></i>
                Estimated timeline: <strong>${rec.estimated_timeline}</strong>
            </div>
        </div>
    `;
}

/**
 * Render recommended tech stack
 */
function renderTechStack(rec) {
    const toolsHtml = rec.tools_details.map((tool, index) => `
        <div class="tool-card bg-gradient-to-br from-white to-gray-50 p-5 rounded-lg border border-gray-200 stagger-item">
            <div class="flex items-start justify-between mb-3">
                <h4 class="font-bold text-lg text-gray-800">${tool.name}</h4>
                <span class="px-3 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">${tool.category}</span>
            </div>
            <p class="text-sm text-gray-600 mb-3">${tool.best_for}</p>
            <div class="space-y-2 text-xs text-gray-500">
                <div><strong>Use cases:</strong> ${tool.use_cases}</div>
                <div><strong>Learning curve:</strong> ${tool.learning_curve}</div>
                <div><strong>Integration:</strong> ${tool.integration_capabilities}</div>
            </div>
        </div>
    `).join('');

    return `
        <div class="bg-white rounded-lg shadow-md p-6">
            <h3 class="text-2xl font-bold text-gray-800 mb-4">
                <i class="fas fa-layer-group text-purple-500"></i>
                Your Recommended Tech Stack
            </h3>

            <div class="bg-purple-50 border-l-4 border-purple-500 p-4 mb-6">
                <p class="text-gray-700">${rec.justification}</p>
            </div>

            <div class="grid md:grid-cols-2 gap-4">
                ${toolsHtml}
            </div>
        </div>
    `;
}

/**
 * Render implementation roadmap
 */
function renderRoadmap(rec) {
    const stepsHtml = rec.implementation_steps.map((step, index) => `
        <div class="flex items-start stagger-item">
            <div class="flex-shrink-0 w-10 h-10 rounded-full bg-blue-600 text-white flex items-center justify-center font-bold mr-4">
                ${index + 1}
            </div>
            <div class="flex-1 bg-gray-50 p-4 rounded-lg">
                <p class="text-gray-800">${step}</p>
            </div>
        </div>
    `).join('');

    return `
        <div class="bg-white rounded-lg shadow-md p-6">
            <h3 class="text-2xl font-bold text-gray-800 mb-4">
                <i class="fas fa-map-marked-alt text-blue-500"></i>
                Implementation Roadmap
            </h3>
            <div class="space-y-4">
                ${stepsHtml}
            </div>
        </div>
    `;
}

/**
 * Render learning resources
 */
function renderLearningResources(rec) {
    const resourcesHtml = rec.learning_resources.map(resource => `
        <a href="${resource.url}" target="_blank" class="resource-link block bg-gradient-to-r from-white to-gray-50 p-4 rounded-lg border border-gray-200 hover:border-blue-400 transition">
            <div class="flex items-start justify-between">
                <div class="flex-1">
                    <h4 class="font-semibold text-gray-800 mb-1">${resource.title}</h4>
                    <div class="flex items-center gap-3 text-sm text-gray-600">
                        <span><i class="fab fa-youtube text-red-600"></i> ${resource.platform}</span>
                        ${resource.duration ? `<span><i class="far fa-clock"></i> ${resource.duration}</span>` : ''}
                        <span class="px-2 py-1 badge-${resource.difficulty} rounded text-xs">${resource.difficulty}</span>
                    </div>
                </div>
                <i class="fas fa-external-link-alt text-gray-400"></i>
            </div>
        </a>
    `).join('');

    return `
        <div class="bg-white rounded-lg shadow-md p-6">
            <h3 class="text-2xl font-bold text-gray-800 mb-4">
                <i class="fas fa-graduation-cap text-green-500"></i>
                Learning Resources
            </h3>

            <div class="bg-green-50 border-l-4 border-green-500 p-4 mb-6">
                <h4 class="font-semibold text-gray-800 mb-2">Suggested Learning Path:</h4>
                <p class="text-gray-700 text-sm">${rec.learning_path}</p>
            </div>

            <div class="space-y-3">
                ${resourcesHtml}
            </div>
        </div>
    `;
}

/**
 * Render detailed cost breakdown
 */
function renderDetailedCosts(rec) {
    const costsHtml = rec.cost_breakdown.map(cost => `
        <div class="cost-item flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div>
                <h4 class="font-semibold text-gray-800">${cost.tool_name}</h4>
                <p class="text-xs text-gray-600 mt-1">${cost.reasoning}</p>
            </div>
            <div class="text-right">
                <div class="text-2xl font-bold text-gray-800">$${cost.monthly_cost.toFixed(2)}</div>
                <span class="px-2 py-1 badge-${cost.tier} rounded text-xs">${cost.tier}</span>
            </div>
        </div>
    `).join('');

    const tipsHtml = rec.cost_optimization_tips.map(tip => `
        <li class="flex items-start">
            <i class="fas fa-lightbulb text-yellow-500 mt-1 mr-2"></i>
            <span class="text-gray-700">${tip}</span>
        </li>
    `).join('');

    return `
        <div class="bg-white rounded-lg shadow-md p-6">
            <h3 class="text-2xl font-bold text-gray-800 mb-4">
                <i class="fas fa-calculator text-yellow-500"></i>
                Detailed Cost Breakdown
            </h3>

            <div class="space-y-3 mb-6">
                ${costsHtml}
            </div>

            <div class="bg-yellow-50 border-l-4 border-yellow-500 p-4">
                <h4 class="font-semibold text-gray-800 mb-3">💡 Cost Optimization Tips:</h4>
                <ul class="space-y-2">
                    ${tipsHtml}
                </ul>
            </div>
        </div>
    `;
}

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Share results (copy link to clipboard)
 */
function shareResults() {
    // In a real app, you'd generate a shareable link
    // For MVP, just copy current URL
    navigator.clipboard.writeText(window.location.href).then(() => {
        alert('✅ Link copied to clipboard! (In production, this would be a shareable results link)');
    });
}

/**
 * Format currency
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// ============================================================================
// INITIALIZATION
// ============================================================================

console.log('🤖 AI Tech Stack Advisor initialized');
console.log(`API URL: ${API_BASE_URL}`);
