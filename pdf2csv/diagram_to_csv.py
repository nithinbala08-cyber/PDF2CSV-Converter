"""Manual CSV representation of the TRM architecture diagram (Figure 1)."""

import pandas as pd
from pathlib import Path

# Structure the architecture diagram from Figure 1 into CSV format
architecture_components = {
    'component_id': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    'component_name': [
        'Input (x) [Question]',
        'Concatenation (+)',
        'Self-Attention',
        'Add & Norm',
        'MLP',
        'Add & Norm',
        'Transformer Block (4x)',
        'Prediction (y) [Answer]',
        'Latent (z) [Reasoning]',
        'Reverse Embedding',
        'Cross-entropy loss',
        'Feedback Loop'
    ],
    'component_type': [
        'input',
        'operation',
        'attention_layer',
        'normalization',
        'feedforward',
        'normalization',
        'block',
        'output',
        'latent_variable',
        'embedding_layer',
        'loss_function',
        'control_flow'
    ],
    'description': [
        'Input question/problem to solve',
        'Combines input x, prediction y, and latent z',
        'Self-attention mechanism within transformer',
        'Add & Normalize layer after self-attention',
        'Multi-layer perceptron feedforward network',
        'Add & Normalize layer after MLP',
        'Complete transformer block repeated 4 times',
        'Model\'s answer/prediction output',
        'Latent reasoning state updated iteratively',
        'Reverse embedding from latent to prediction space',
        'Training objective function',
        'Iterative refinement loop (Nsup = 16 times)'
    ],
    'connects_from': [
        'None (initial input)',
        'Components 1, 8, 9',
        'Component 2',
        'Components 3, 2',
        'Component 4',
        'Components 5, 4',
        'Component 2',
        'Component 10',
        'Component 10 (previous iteration)',
        'Component 7',
        'Component 10',
        'Component 9 back to itself'
    ],
    'connects_to': [
        'Component 2',
        'Component 3',
        'Component 4',
        'Component 5',
        'Component 6',
        'Component 7/10',
        'Component 10',
        'Component 2, 11',
        'Component 2, 12',
        'Components 8, 11',
        'None (final output)',
        'Component 9 (next iteration)'
    ],
    'flow_type': [
        'forward',
        'merge',
        'forward',
        'residual',
        'forward',
        'residual',
        'forward',
        'forward',
        'recurrent',
        'forward',
        'backward (gradient)',
        'recurrent'
    ],
    'page_location': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
}

# Create process flow steps
process_steps = {
    'step_number': [1, 2, 3, 4, 5],
    'step_name': [
        'Step 1-n: Update z given x, y, z',
        'Improve latent z',
        'Step n+1: Update y given y, z',
        'Improve prediction y',
        'Repeat (Applied Nsup = 16 times)'
    ],
    'operation': [
        'Latent update',
        'Reasoning refinement',
        'Prediction update',
        'Answer refinement',
        'Full iteration'
    ],
    'inputs': [
        'x (question), y (current prediction), z (current latent)',
        'Previous z state',
        'y (current prediction), z (refined latent)',
        'Previous y',
        'All components'
    ],
    'outputs': [
        'Updated z',
        'Refined latent representation',
        'Updated y',
        'Refined prediction',
        'Final prediction y'
    ],
    'iterations': [
        'n times',
        'n times',
        '1 time per cycle',
        '1 time per cycle',
        '16 times total (Nsup=16)'
    ]
}

# Save to CSV files
def save_architecture_csvs(output_dir: Path):
    """Save the architecture diagram structure as CSVs."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Components CSV
    components_df = pd.DataFrame(architecture_components)
    components_file = output_dir / "figure1-architecture-components.csv"
    components_df.to_csv(components_file, index=False)
    print(f"✓ Saved components: {components_file}")
    
    # Process steps CSV
    steps_df = pd.DataFrame(process_steps)
    steps_file = output_dir / "figure1-process-flow.csv"
    steps_df.to_csv(steps_file, index=False)
    print(f"✓ Saved process flow: {steps_file}")
    
    # Connection matrix (adjacency matrix for graph representation)
    connection_matrix = pd.DataFrame(
        0,  # Initialize with zeros
        index=architecture_components['component_name'],
        columns=architecture_components['component_name']
    )
    
    # Mark connections (1 = connected, 0 = not connected)
    connections = [
        ('Input (x) [Question]', 'Concatenation (+)'),
        ('Concatenation (+)', 'Self-Attention'),
        ('Self-Attention', 'Add & Norm'),
        ('Add & Norm', 'MLP'),
        ('MLP', 'Add & Norm'),
        ('Transformer Block (4x)', 'Reverse Embedding'),
        ('Reverse Embedding', 'Prediction (y) [Answer]'),
        ('Reverse Embedding', 'Cross-entropy loss'),
        ('Prediction (y) [Answer]', 'Concatenation (+)'),
        ('Latent (z) [Reasoning]', 'Concatenation (+)'),
        ('Latent (z) [Reasoning]', 'Feedback Loop'),
        ('Feedback Loop', 'Latent (z) [Reasoning]'),
    ]
    
    for source, target in connections:
        if source in connection_matrix.index and target in connection_matrix.columns:
            connection_matrix.loc[source, target] = 1
    
    matrix_file = output_dir / "figure1-connection-matrix.csv"
    connection_matrix.to_csv(matrix_file)
    print(f"✓ Saved connection matrix: {matrix_file}")
    
    print(f"\n📊 Created {len(components_df)} components and {len(steps_df)} process steps")
    return components_file, steps_file, matrix_file


if __name__ == "__main__":
    import sys
    
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "cvs.output/pdftest3_output"
    save_architecture_csvs(output_dir)
