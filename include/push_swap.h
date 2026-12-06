#ifndef PUSH_SWAP_H
# define PUSH_SWAP_H

#include <unistd.h> 

typedef enum e_op
{
	OP_SA,
	OP_SB,
	OP_SS,
	OP_PA,
	OP_PB,
	OP_RA,
	OP_RB,
	OP_RR,
	OP_RRA,
	OP_RRB,
	OP_RRR,
	OP_COUNT
}	t_op;

typedef enum e_strat
{
	STRAT_ADAPTIVE,
	STRAT_SIMPLE,
	STRAT_MEDIUM,
	STRAT_COMPLEX
}	t_strat;

typedef struct s_opts
{
	t_strat	strat;
	int		bench;
}	t_opts;

typedef struct s_stack
{
	int	*d;
	int	head;
	int	size;
	int	cap;
}	t_stack;

typedef struct s_ctx
{
	t_stack	a;
	t_stack	b;
	int		count[OP_COUNT];
	int		total;
	double	disorder;
	t_strat	engine;
}	t_ctx;

int			parse_args(int argc, char **argv, t_opts *o, int **vals);

# endif
