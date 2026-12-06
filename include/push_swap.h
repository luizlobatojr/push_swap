#ifndef PUSH_SWAP_H
# define PUSH_SWAP_H

#include <unistd.h> 

typedef enum e_op 
{
	SA, SB, SS, PA, PB, RA, RB, RR, RRA, RRB, RRR, OP_NONE
}	t_op;

typedef enum  e_stack
{
	STRAT_ADAPTIVE,
	STRAT_SIMPLE,
	STRAT_MEDIUM,
	STRAT_COMPLEX
}	t_stack;

typedef struct s_stack
{
	int	*data;
	int	cap;
	int	head;
	int	size;
}	t_stack;

# endif
