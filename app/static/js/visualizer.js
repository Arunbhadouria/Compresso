/**
 * Compresso Algorithm Laboratory - Visualization Engine
 */

document.addEventListener('DOMContentLoaded', () => {
    // --- UI Elements ---
    const labInput = document.getElementById('lab-input');
    const runLabBtn = document.getElementById('run-lab');
    const vizControls = document.getElementById('viz-controls');
    const prevBtn = document.getElementById('prev-step');
    const nextBtn = document.getElementById('next-step');
    const playPauseBtn = document.getElementById('play-pause');
    const resetBtn = document.getElementById('reset-viz');
    const progressBar = document.getElementById('viz-progress-bar');
    const stepLabel = document.getElementById('step-label');
    const freqList = document.getElementById('freq-list');
    const codesList = document.getElementById('codes-list');

    // --- State ---
    let journal = [];
    let currentStepIndex = 0;
    let isPlaying = false;
    let playbackInterval = null;
    let codes = {};
    let frequencies = {};

    // --- D3 Initialization ---
    const svg = d3.select("#tree-svg");
    let width = document.getElementById('tree-panel').clientWidth;
    let height = 600; // Increased height for standalone
    const margin = { top: 60, right: 40, bottom: 40, left: 40 };

    const g = svg.append("g");

    // Zoom behavior for larger trees
    const zoom = d3.zoom().on("zoom", (event) => {
        g.attr("transform", event.transform);
    });
    svg.call(zoom);

    // --- Logic ---

    // Auto-load from SessionStorage
    const storedInput = sessionStorage.getItem('lab_input');
    if (storedInput) {
        labInput.value = storedInput;
        // sessionStorage.removeItem('lab_input'); // Keep it or clear? Let's clear so it's one-time
        setTimeout(() => runLabBtn.click(), 500);
    }

    runLabBtn.addEventListener('click', async () => {
        const text = labInput.value.trim();
        if (!text) return;

        runLabBtn.disabled = true;
        runLabBtn.textContent = 'Analyzing...';

        try {
            const response = await fetch('/api/visualize', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text })
            });

            const result = await response.json();
            if (result.success) {
                journal = result.journal;
                codes = result.codes;
                frequencies = result.frequencies;
                initViz();
            } else {
                alert(result.error);
            }
        } catch (e) {
            alert("Visualization failed.");
        } finally {
            runLabBtn.disabled = false;
            runLabBtn.textContent = 'Visualize Text';
        }
    });

    // --- Integration with Main context ---
    document.addEventListener('initVisualizer', (e) => {
        const result = e.detail;
        journal = result.journal;
        codes = result.codes;
        frequencies = result.frequencies;
        initViz();
    });

    function initViz() {
        currentStepIndex = 0;
        isPlaying = false;
        if (playbackInterval) clearInterval(playbackInterval);
        playPauseBtn.textContent = 'Play';

        vizControls.classList.remove('hidden');
        renderStep();
        renderStaticInfo();
        
        // Scroll to viz
        document.getElementById('lab-section').scrollIntoView({ behavior: 'smooth' });
    }

    function renderStaticInfo() {
        // Render frequencies
        freqList.innerHTML = '';
        Object.entries(frequencies).sort((a,b) => b[1] - a[1]).forEach(([char, count]) => {
            const div = document.createElement('div');
            div.className = 'freq-item';
            div.innerHTML = `<span>'${char}'</span> <span>${count}</span>`;
            freqList.appendChild(div);
        });

        // Codes start empty or based on current step
        codesList.innerHTML = '';
    }

    function renderStep() {
        const step = journal[currentStepIndex];
        if (!step) return;

        updateProgressBar();
        stepLabel.textContent = `Step ${currentStepIndex + 1} / ${journal.length}: ${step.step.toUpperCase()}`;

        // Build a hierarchical structure from the current heap/nodes
        const data = buildHierarchy(step);
        updateTree(data);

        // Update codes list if we are at the end
        if (currentStepIndex === journal.length - 1) {
            renderFinalCodes();
        } else {
            codesList.innerHTML = '<p style="color:var(--text-light);font-size:0.8rem">Tree construction in progress...</p>';
        }
    }

    function buildHierarchy(step) {
        // Huffman trees are tricky to visualize mid-process as they are several disconnected trees (a forest)
        // We will create a dummy root to connect all current forest roots for D3 layout
        const forestRoots = step.heap.filter(n => {
            // A node is a root of its own tree in the forest if it's not a child of anyone else IN THE HEAP
            // Actually, any node in the 'heap' is a root of its own component.
            return true;
        });

        return {
            name: "root",
            isDummy: true,
            children: forestRoots.map(node => convertToD3(node, step.heap))
        };
    }

    function convertToD3(node, allNodes) {
        const d3Node = {
            id: node.id,
            name: node.char !== null ? `'${node.char}'` : `(${node.freq})`,
            freq: node.freq,
            isLeaf: node.char !== null
        };

        // Find children if any. Note: node.left and node.right are IDs
        // But the step.heap might not contain the children of the nodes!
        // WE NEED THE FULL TREE STRUCTURE AT EACH STEP.
        // I should have sent the nodes and their children in the journal.
        // Wait, node.to_dict() in huffman.py includes left/right IDs.
        // But those nodes might not be in the 'heap' array of the current step.
        // I need to search through ALL nodes created so far.
        // Let's assume the frontend keeps a cache of all nodes.
        
        // Actually, let's simplify: the journal stores 'parent', 'node1', 'node2'.
        // We can reconstruct the tree components.
        
        // RE-THINK: Best way to visualize forest is to just show the nodes in the heap as roots.
        // I will use a simple recursive fetch from a global node cache.
        return d3Node; 
    }

    // --- RE-IMPLEMENTING HIERARCHY FOR HUFFMAN ---
    // A better approach: The server sends the full tree structure at each step somehow, 
    // or we reconstruct it.
    
    // Let's use a simpler visualization for now: just the final tree if that's easier, 
    // but the user wanted animation.
    
    // I'll update huffman.py to be more verbose if needed, 
    // but let's try to make sense of what we have.
    // Every node has an ID. node1 and node2 merge into 'parent'.
    
    let globalNodeCache = {};

    function updateTree(forestData) {
        // For Huffman, it's better to render the forest as detached trees.
        // We'll use D3's tree layout but handle multiple roots.
        g.selectAll("*").remove();

        const step = journal[currentStepIndex];
        const roots = step.heap;
        
        // Update cache with any nodes in this step
        roots.forEach(n => globalNodeCache[n.id] = n);
        if (step.node1) globalNodeCache[step.node1.id] = step.node1;
        if (step.node2) globalNodeCache[step.node2.id] = step.node2;
        if (step.parent) globalNodeCache[step.parent.id] = step.parent;

        // FIXED SPACING FOR CONGESTION
        // nodeSize([horizontal_spacing, vertical_spacing])
        const treeLayout = d3.tree().nodeSize([80, 120]);

        // Let's try to render the forest by connecting them to a hidden virtual root
        const root = d3.hierarchy(createVirtualRoot(roots));
        treeLayout(root);

        // Calculate offset to center the tree initially
        const descendants = root.descendants().filter(d => !d.data.isVirtual);
        if (descendants.length > 0) {
            const minX = d3.min(descendants, d => d.x);
            const maxX = d3.max(descendants, d => d.x);
            const treeWidth = maxX - minX;
            const centerOffset = width / 2 - (minX + treeWidth / 2);
            g.attr("transform", `translate(${centerOffset}, ${margin.top})`);
        }

        // Links
        g.selectAll(".link")
            .data(root.links().filter(d => !d.source.data.isVirtual))
            .enter().append("path")
            .attr("class", d => `link ${isHighlightLink(d, step) ? 'highlight' : ''}`)
            .attr("d", d3.linkVertical()
                .x(d => d.x)
                .y(d => d.y));

        // Nodes
        const node = g.selectAll(".node")
            .data(root.descendants().filter(d => !d.data.isVirtual))
            .enter().append("g")
            .attr("class", d => `node ${d.data.char ? 'leaf' : ''} ${isHighlightNode(d, step) ? 'highlight' : ''}`)
            .attr("transform", d => `translate(${d.x},${d.y})`);

        node.append("circle").attr("r", 20);

        node.append("text")
            .attr("dy", ".35em")
            .text(d => d.data.char !== null ? `'${d.data.char}'` : d.data.freq);
            
        // Labels for edge bits
        g.selectAll(".edge-label")
            .data(root.links().filter(d => !d.source.data.isVirtual))
            .enter().append("text")
            .attr("class", "edge-label")
            .attr("x", d => (d.source.x + d.target.x) / 2)
            .attr("y", d => (d.source.y + d.target.y) / 2)
            .attr("dy", "-0.5em")
            .style("fill", "var(--text-light)")
            .style("font-size", "10px")
            .text(d => d.source.data.left === d.target.data.id ? "0" : "1");
    }

    function createVirtualRoot(heapNodes) {
        return {
            isVirtual: true,
            children: heapNodes.map(id => expandNode(id))
        };
    }

    function expandNode(nodeOrId) {
        const node = typeof nodeOrId === 'object' ? nodeOrId : globalNodeCache[nodeOrId];
        if (!node) return { name: '?' };

        const d3Node = { ...node };
        d3Node.children = [];
        if (node.left !== null) d3Node.children.push(expandNode(node.left));
        if (node.right !== null) d3Node.children.push(expandNode(node.right));
        
        if (d3Node.children.length === 0) delete d3Node.children;
        return d3Node;
    }

    function isHighlightNode(d, step) {
        if (!step.node1) return false;
        return d.data.id === step.node1.id || d.data.id === step.node2?.id || d.data.id === step.parent.id;
    }

    function isHighlightLink(d, step) {
        if (!step.parent) return false;
        return d.source.data.id === step.parent.id;
    }

    function renderFinalCodes() {
        codesList.innerHTML = '';
        Object.entries(codes).sort().forEach(([char, code]) => {
            const div = document.createElement('div');
            div.className = 'code-item highlight';
            div.innerHTML = `<span>'${char}'</span> <span>${code}</span>`;
            codesList.appendChild(div);
        });
    }

    // --- Controls ---

    nextBtn.addEventListener('click', () => {
        if (currentStepIndex < journal.length - 1) {
            currentStepIndex++;
            renderStep();
        }
    });

    prevBtn.addEventListener('click', () => {
        if (currentStepIndex > 0) {
            currentStepIndex--;
            renderStep();
        }
    });

    playPauseBtn.addEventListener('click', () => {
        if (isPlaying) {
            pause();
        } else {
            play();
        }
    });

    resetBtn.addEventListener('click', () => {
        pause();
        currentStepIndex = 0;
        renderStep();
    });

    function play() {
        if (currentStepIndex >= journal.length - 1) currentStepIndex = 0;
        isPlaying = true;
        playPauseBtn.textContent = 'Pause';
        playbackInterval = setInterval(() => {
            if (currentStepIndex < journal.length - 1) {
                currentStepIndex++;
                renderStep();
            } else {
                pause();
            }
        }, 1000);
    }

    function pause() {
        isPlaying = false;
        playPauseBtn.textContent = 'Play';
        if (playbackInterval) clearInterval(playbackInterval);
    }

    function updateProgressBar() {
        const percent = ((currentStepIndex + 1) / journal.length) * 100;
        progressBar.style.width = `${percent}%`;
    }
});
