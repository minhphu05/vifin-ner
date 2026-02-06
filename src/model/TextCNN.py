import torch
from torch import nn
from torch.nn import functional as F

class TextCNN_NER(nn.Module):
    def __init__(
        self,
        vocab_size: int,
        embedding_dim: int,
        filter_size: list,
        num_tags: int,
        padding_idx: int = 0,
        n_filters: int = 128,
        dropout: float = 0.3
    ):
        super().__init__()

        self.embedding = nn.Embedding(
            vocab_size,
            embedding_dim,
            padding_idx=padding_idx
        )

        # Conv1D cho sequence
        self.convs = nn.ModuleList([
            nn.Conv1d(
                in_channels=embedding_dim,
                out_channels=n_filters,
                kernel_size=fs,
                padding=fs // 2     # GIỮ seq_len
            )
            for fs in filter_size
        ])

        self.dropout = nn.Dropout(dropout)

        # Linear theo token
        self.fc = nn.Linear(
            in_features=n_filters * len(filter_size),
            out_features=num_tags
        )

    def forward(self, input_ids, lengths=None):
        """
        input_ids: (N, L)
        """

        # (N, L, E)
        x = self.embedding(input_ids)

        # (N, E, L)
        x = x.transpose(1, 2)

        # Conv + ReLU
        conv_outs = [F.relu(conv(x)) for conv in self.convs]

        # (N, C_total, L)
        x = torch.cat(conv_outs, dim=1)

        x = self.dropout(x)

        # (N, L, C_total)
        x = x.transpose(1, 2)

        # Token-level logits
        logits = self.fc(x)   # (N, L, num_tags)

        return logits

        

# import torch 
# from torch import nn
# from torch.nn import functional as F

# class TextCNN(nn.Module):
#     def __init__(
#         self,
#         vocab_size: int,
#         embedding_dim: int,
#         filter_size: list,
#         num_tags: int,
#         padding_idx: int = 0,
#         n_filters: int = 0,
#         dropout: float = 0.3
#     ) -> None:
#         super().__init__()
#         # Embedding Layer
#         self.embedding = nn.Embedding(
#             num_embeddings=vocab_size,
#             embedding_dim=embedding_dim,
#             padding_idx=padding_idx
#         )
        
#         # Convolution Layer
#         self.convs = nn.ModuleList([
#             nn.Conv2d(
#                 in_channels=1,
#                 out_channels=n_filters,
#                 kernel_size=(fs, embedding_dim),
#                 stride=1,
#                 padding=0
#             )
#             for fs in filter_size
#         ])
        
#         # Dropout Layer
#         self.dropout = nn.Dropout(dropout)
        
#         # Fully Connected Layer
#         self.fc = nn.Linear(
#             in_features=len(filter_size) * n_filters,
#             out_features=num_tags
#         )
    
#     def forward(
#         self,
#         x: torch.Tensor,
#         labels=None
#     ) -> None:
#         # x shape: (batch_size, sentence length)
        
#         # embedding shape: (batch size, sentence length, embedding dim)
#         embedded = self.embedding(x)
        
#         # Convert to shape: (batch size, 1, sentence length, embedding dim)
#         embedded = embedded.unsqueeze(1)
        
#         # Convolution & Max-Pooling Over time
#         # After Conv: (batch size, n_filters, seq_length - filter_size + 1, 1) -squeeze(3)
#             # --> (batch size, n_filters, seq_length - filter_size + 1) ~ (N, C, L)
#         conved = [F.relu(
#             conv(embedded)
#         ).squeeze(3) 
#         for conv in self.convs]
        
#         # [(N, C, L),...] -> [(N, C, 1),...] -> [(N, C), ...]
#         pooled = [
#             F.max_pool1d(
#                 conv, conv.shape[2]
#             ).squeeze(2) for conv in conved
#         ]
        
#         # Concatenate Pooled Features
#         # (N, n_filters * len(filter_sizes))
#         cat = self.dropout(torch.cat(pooled, dim=1))
        
#         logits = self.fc(cat)
        
#         return logits