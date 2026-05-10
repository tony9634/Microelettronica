Vs 1L 0L; down, l=Vs
W 1L 1; right=0.75
W 0L 0; right=0.75

Rpar 1 0; down, l=R_s

Rs 2 2a; down
Cable1; right=2, kind=coax, l=Z_0

W 1 Cable1.in; right=0.5, i = i
W Cable1.out 2; right=0.5

W Cable1.ignd 1_0; down=0.75
W 14_0 1_0; right=0.5

W 1_0 0; down=0.5, ground
W 2a 0; down=0.5, ground
; draw_nodes=connections, label_nodes=none, label_ids=none