/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   push_swap.h                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/09 18:36:49 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 23:36:28 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef PUSH_SWAP_H
# define PUSH_SWAP_H

# include <unistd.h>
# include <stdlib.h>
# include <limits.h>

typedef struct s_node
{
	int				value;
	int				index;
	struct s_node	*prev;
	struct s_node	*next;
}	t_node;

typedef struct s_bench
{
	unsigned long long	sa;
	unsigned long long	sb;
	unsigned long long	ss;
	unsigned long long	pa;
	unsigned long long	pb;
	unsigned long long	ra;
	unsigned long long	rb;
	unsigned long long	rr;
	unsigned long long	rra;
	unsigned long long	rrb;
	unsigned long long	rrr;
}	t_bench;

typedef struct s_stack
{
	t_node	*top;
	int		size;
	t_bench	*bench;
}	t_stack;

typedef enum e_strategy
{
	STRATEGY_ADAPTIVE,
	STRATEGY_SIMPLE,
	STRATEGY_MEDIUM,
	STRATEGY_COMPLEX
}	t_strategy;

t_strategy	ft_select_adaptive(int size, double disorder);
void		ft_stack_init(t_stack *stack);
t_node		*ft_node_new(int value);
void		ft_stack_add_back(t_stack *stack, t_node *new_node);
void		ft_stack_add_front(t_stack *stack, t_node *new_node);
void		ft_stack_clear(t_stack *stack);
int			ft_swap_top(t_stack *stack);
void		sa(t_stack *stack);
void		sb(t_stack *stack);
void		ss(t_stack *stack_a, t_stack *stack_b);
void		ft_push(t_stack *src, t_stack *dst);
void		pa(t_stack *stack_a, t_stack *stack_b);
void		pb(t_stack *stack_a, t_stack *stack_b);
void		ft_rotate(t_stack *stack);
void		ra(t_stack *stack_a);
void		rb(t_stack *stack_b);
void		rr(t_stack *stack_a, t_stack *stack_b);
void		ft_reverse_rotate(t_stack *stack);
void		rra(t_stack *stack_a);
void		rrb(t_stack *stack_b);
void		rrr(t_stack *stack_a, t_stack *stack_b);
int			ft_parse_number(const char *str, int *result);
int			ft_check_duplicates(t_stack *stack);
char		**ft_split_args(const char *str);
void		ft_free_tokens(char **tokens);
int			ft_parse_args(int argc, char **argv, t_stack *stack);
int			ft_stack_is_sorted(t_stack *stack);
void		ft_index_stack(t_stack *stack);
void		radix_sort(t_stack *stack_a, t_stack *stack_b);
void		simple_sort(t_stack *stack_a, t_stack *stack_b);
void		medium_sort(t_stack *stack_a, t_stack *stack_b);
int			medium_get_chunk_size(int size);
void		medium_move_max_to_top(t_stack *stack, int position);
int			medium_find_max_position(t_stack *stack);
int			ft_parse_options(int argc, char **argv,
				t_strategy *strategy, int *bench);
int			ft_is_option(const char *arg);
double		ft_compute_disorder(t_stack *stack);
void		ft_print_bench(t_bench *bench, double disorder,
				t_strategy strategy);

#endif
